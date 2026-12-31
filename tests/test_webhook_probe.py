"""webhook_probe.py against the signature examples the senders publish, and against the sample receiver on 127.0.0.1."""
import contextlib
import importlib.util
import io
import os
import pathlib
import shlex
import sqlite3
import sys
import tempfile
import threading

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/integrations-engineer-agent/scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


probe, sample = load("webhook_probe"), load("sample_receiver")
SECRET = "test_secret"
PY = shlex.quote(sys.executable)


def run(*args, secret=SECRET):
    out, err = io.StringIO(), io.StringIO()
    os.environ["WEBHOOK_SECRET"] = secret
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = probe.main(list(args))
        except SystemExit as stop:
            code = stop.code
    text = out.getvalue() + err.getvalue()
    assert not secret.strip() or secret not in text, "the secret was printed"
    return code, text


@contextlib.contextmanager
def shop(wrong, secret=SECRET):
    with tempfile.TemporaryDirectory() as folder:
        db = os.path.join(folder, "shop.db")
        srv = sample.server(db, secret, wrong, 0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        count = f"{PY} -c \"import sqlite3;print(sqlite3.connect('{db}').execute('select count(*) from orders').fetchone()[0])\""
        try:
            yield f"http://127.0.0.1:{srv.server_port}/webhooks/stripe", count, db, folder
        finally:
            srv.shutdown()
            srv.server_close()


def test_github_published_example():
    got = probe.sign("github", "It's a Secret to Everybody", b"Hello, World!", 0, "x")
    assert got["X-Hub-Signature-256"] == "sha256=757107ea0eb2509fc211221cce984b8a37570b6d7586c22c46f4379c8b043e17"


def test_slack_published_example():
    body = (b"token=xyzz0WbapA4vBCDEFasx0q6G&team_id=T1DC2JH3J&team_domain=testteamnow&channel_id=G8PSS9T3V&channel_name=foobar"
            b"&user_id=U2CERLKJA&user_name=roadrunner&command=%2Fwebhook-collect&text=&response_url=https%3A%2F%2Fhooks.slack.com"
            b"%2Fcommands%2FT1DC2JH3J%2F397700885554%2F96rGlfmibIGlgcZRskXaIFfN&trigger_id=398738663015.47445629121."
            b"803a0bc887a14d10d2c447fce8b6703c")
    got = probe.sign("slack", "8f742231b10e8888abcd99" + "yyyzzz85a5", body, 1_531_420_618, "")
    assert got["X-Slack-Signature"] == "v0=a2114d57b48eac39b9ad189dd8316235a7b4a8d21a10bd27519666489c69b503"


def test_mistakes_are_found():
    with shop(True) as (url, count, _, _f):
        code, text = run(url, "--as", "stripe", "--count", count, "--wait", "0.3")
    assert code == 1
    for words in ("no signature at all: accepted", "signed 10 minutes ago: accepted", "refused events still changed", "it must be 1",
                  "other spacing and an accent is refused"):
        assert words in text, (words, text)


def test_repaired_route_passes_and_really_counted():
    with shop(False) as (url, count, db, _f):
        code, text = run(url, "--as", "stripe", "--count", count, "--wait", "0.3")
        with sqlite3.connect(db) as link:
            rows = link.execute("select count(*) from orders").fetchone()[0]
    assert code == 0 and "0 FAIL, 0 NOT PROVEN" in text, text
    assert rows == 3  # the first, the one with other spacing, one of the five copies


def test_without_count_it_does_not_say_all_good():
    with shop(False) as (url, *_):
        code, text = run(url, "--as", "stripe")
    assert code == 0 and "NOT PROVEN whether a repeated event counts twice" in text and "1 NOT PROVEN" in text


def test_wrong_secret_stops_and_proves_nothing():
    with shop(False, "another") as (url, *_):
        code, text = run(url, "--as", "stripe")
    assert code == 2 and "would prove nothing" in text and "0 FAIL" not in text


def test_bad_input_stops():
    here = "http://127.0.0.1:9/x"
    assert run(here, "--as", "stripe", secret="")[0] == 2
    code, text = run(here, "--as", "stripe", secret="abc\n")
    assert code == 2 and "line break" in text
    assert run("https://shop.example/hook", "--as", "stripe")[0] == 2
    assert run(here, "--as", "standard", secret="whsec_***")[0] == 2
    assert run(here, "--as", "paddle")[0] == 2  # nobody listens there
    with shop(False) as (url, _c, _d, folder):
        for name, words in (("empty.json", ""), ("list.json", "[]"), ("broken.json", "{")):
            path = pathlib.Path(folder, name)
            path.write_text(words)
            assert run(url, "--as", "stripe", "--body", str(path))[0] == 2, name
        assert run(url, "--as", "stripe", "--body", os.path.join(folder, "gone.json"))[0] == 2
        assert run(url, "--as", "stripe", "--count", f"{PY} -c \"print('3 orders')\"")[0] == 2


def test_count_reads_thousands_and_unrelated_event_is_not_proven():
    with shop(False) as (url, *_):
        code, text = run(url, "--as", "stripe", "--count", f"{PY} -c \"print('1,234')\"", "--wait", "0")
    assert "from 1234 to 1234" in text and "NOT PROVEN" in text and "counted once" not in text

# Changelog

All notable changes to Integrations Engineer are listed here. Versions follow semantic versioning.

## v0.6.2

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.6.1

- The page has a new title: "Integrations Engineer: connect your product to the tools your customers use". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.6.0

- New: `scripts/webhook_probe.py` signs events like Stripe, Paddle, GitHub, Slack, Shopify, Lemon Squeezy or Standard Webhooks and sends your own test route a changed, an unsigned, an old and a repeated one plus five copies at once. It uses the network for the one address you name. Tests included.
- New: `scripts/sample_receiver.py`, an invented shop's route with mistakes or repaired, to try the probe on.
- New: `references/webhook-senders.md`: what seven senders sign, how long they wait, what they send again and which id to keep. Read on 31 December 2026, with links.
- Changed: one person is the default. `SKILL.md` starts with a result and is shorter.
- The checks on GitHub run the tests.

## v0.5.0

- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.4.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.3.0

- Setup guide template now uses the same labels as SKILL.md: proven, documented, untested (it said Proven, Read, Untested).
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `integrations-engineer-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.

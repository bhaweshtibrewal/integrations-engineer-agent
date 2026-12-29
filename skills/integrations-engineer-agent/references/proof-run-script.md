# Scripted proof run

A proof shows a client really works, not only that it should. Run it against a test workspace with a test credential.

## Steps

1. **Setup.** Two test workspaces (A and B). A test credential for A only. Note the server commit you test against.
2. **Connect.** Send `initialize`. Record the protocol version and server info.
3. **List tools.** Send `tools/list`. Compare names, titles and annotations with the expected list.
4. **Call each changed tool** with valid input. Check the output shape field by field.
5. **Bounds.** Call with a too-long string. Expect a validation error, not a crash.
6. **Outsider.** Call a tool naming workspace B with A's credential. Expect a refusal with no data.
7. **Revoked credential.** Revoke it, call again, expect 401.
8. **Save the transcript** with every token replaced by `<redacted>`.

## Minimal shell sketch

```bash
URL="https://<test-server>/mcp"
AUTH="Authorization: Bearer $TEST_KEY"   # read from the environment, never typed inline
curl -s -X POST "$URL" -H "$AUTH" -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | jq '.result.tools[].name'
```

## Result block

```markdown
## Proof: <client or tool>
Server commit: <sha>
Steps passed: <n of 8>
Failures: <step, what happened>
Transcript: <path, secrets redacted>
Label for guides: proven | partly proven
```

## Filled example (invented)

```markdown
## Proof: desktop AI client, list_tasks due date
Server commit: 4f2c9e1
Steps passed: 8 of 8
1. connect with test key            ok
2. tools/list                       12 tools, matches the public list
3. call list_tasks as member        3 tasks, each with due_date
4. output shape                     matches schema v2
5. call list_tasks as outsider      JSON-RPC error -32001, no data
6. string over max length           refused with a schema error
7. unchanged tool search            same answer as before the change
8. token absent from transcript     ok
Failures: none
Transcript: proofs/list-tasks-due-date.txt (secrets redacted)
Label for guides: proven
```

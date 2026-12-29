# MCP tool checklist

## Changing what a tool returns

- [ ] The field comes from the route handler's output. If the route does not return it, request a route change.
- [ ] Every caller type sees only what the route shows them. Test as an outsider.
- [ ] The description says what the tool does, when to use it and its limits, in plain words.
- [ ] Existing clients get unchanged output for anything not in scope.

## Adding a tool

- [ ] Name: short, verb first, snake_case (for example `create_task`).
- [ ] Title: human readable.
- [ ] Description: its job, the moment to call it, what it refuses and its bounds.
- [ ] Input schema: every string has a `maxLength`. Arrays have `maxItems`. Required fields listed.
- [ ] Annotations: mark lookups with `readOnlyHint: true`. Mark edits and deletions with `destructiveHint: true`.
  `idempotentHint` where a repeat call has no extra effect.
- [ ] Handler: resolves the caller and workspace first, then calls the route handler.
- [ ] Errors: JSON-RPC errors with a plain message. No stack traces.
- [ ] Tests: annotations, input bounds, outsider refused, happy path.

## Admission (every request)

1. Resolve the credential (API key or OAuth token) to a caller and its allowed workspaces.
2. Check access to the workspace named in the request before running any method.
3. Refuse with a JSON-RPC error, not an HTML page or a redirect.
4. Never block MCP or well-known discovery paths by user agent.

## The tool-count sweep

The number and list of tools is a public claim. When it changes:

```bash
grep -rn -E "[0-9]+ tools|tool list|<old count in words>" docs site plugins starters README.md
```

Use `grep -E` for alternation. Re-run the search yourself. Line numbers drift. Leave history files that record the
past alone. After deploy, ask directory listings to rescan if they cache tools.

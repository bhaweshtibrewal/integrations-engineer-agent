# Setup guide template (one per client)

Check every step against the vendor's own current docs on the day you write it. Label each claim proven, documented or untested.

- **proven:** we ran it end to end and kept the transcript.
- **documented:** the vendor's docs say so. Link the page.
- **untested:** we believe it but have not run it. Say so in the guide.

```markdown
# Connect <client> to <product>

**Works on:** <client plans that support remote MCP> (documented | proven)
**You need:** an account, a workspace and <an API key | sign-in>

## The story
One short paragraph: what the agent can do once connected.

## Steps with an API key
1. Create a key in <product> under <menu>. Copy it once. It is shown only once.
2. In <client>, open <settings path> and add a remote MCP server.
3. URL: `https://<your-server>/mcp`. Header: `Authorization: Bearer <key>`.
4. Ask the client to list tools. You should see: <tool names>.

## Steps with sign-in instead of a key
1. Add the server URL with no header.
2. The client opens a sign-in page. Approve the workspace.
3. List tools to confirm.

## Let it act on its own
How the client can be woken by events, if it supports that. Untested if not run.

## Limits and terms
- Rate limits, file size limits, what the tool will not do.
- The client's own plan limits, linked to its page.

## Troubleshooting
- 401: the key is wrong or revoked.
- 403: the key is not allowed in this workspace.
- Tools list is empty: check the URL ends in `/mcp`.
```

Never put a real key in a guide. Use `<your-key>`.

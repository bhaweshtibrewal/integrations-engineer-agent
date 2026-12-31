<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Integrations Engineer Agent: Connect another service and prove that one payment is never counted twice. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Integrations Engineer: connect your product to the tools your customers use

AI agent skill for Claude, ChatGPT and Gemini. Works in Claude Code, Codex, Cursor and GitHub Copilot too.

<h3>Connect another service and prove that one payment is never counted twice.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.6.1" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/integrations-engineer-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="From the worked example: an invented shop's webhook counts one event five times and lets unsigned ones in, then passes after four edits." width="100%"></picture></p>

</div>

**Integrations Engineer Agent** is a free, open-source AI agent skill. It builds and maintains MCP tools, OAuth sign-in for MCP clients, plugin packages, setup guides and scripted end-to-end checks. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>Each sender has its own rules</h3>

<img align="right" src="assets/row-1.svg" alt="Each sender has its own rules: quoted from the worked example" width="470">

A table says what seven senders sign, how long they wait and what they send again.

<br clear="all">

<h3>A retry never makes a second contact</h3>

<img align="right" src="assets/row-2.svg" alt="A retry never makes a second contact: quoted from the worked example" width="470">

When the other service fails and recovers, the same key goes with each try, so it still makes one record.

<br clear="all">

<h3>Outsiders get no data</h3>

<img align="right" src="assets/row-3.svg" alt="Outsiders get no data: quoted from the worked example" width="470">

The proof run also calls the tool as someone who should not see the answer.

<br clear="all">

<h3>Keys stay out of the logs</h3>

<img align="right" src="assets/row-4.svg" alt="Keys stay out of the logs: quoted from the worked example" width="470">

It reads the log after a failed call to make sure no token was written there.

<br clear="all">

**What it won't do:** the route handlers that tools call (use the [Backend Engineer Agent](https://github.com/bhaweshtibrewal/backend-engineer-agent)) or background agent runs (use the [Agent Runtime Engineer Agent](https://github.com/bhaweshtibrewal/agent-runtime-engineer-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

**One customer, three confirmation mails.** Payment services send an event again when your answer is late. Sometimes two copies come at
once. And anybody can post to your address. Your own tests send one polite event. The probe signs like the real sender and
sends the rude ones to your test route:

```text
$ python3 scripts/webhook_probe.py http://127.0.0.1:8798/webhooks/stripe --as stripe --count "..."
  FAIL       no signature at all: accepted (200)
  FAIL       signed 10 minutes ago: accepted (200)
  FAIL       one new event in five copies and one repeat: your count grew by 5, it must be 1
5 FAIL, 0 NOT PROVEN, 3 ok.
```

Shortened, from the invented shop in this repo: start `sample_receiver.py --mistakes` beside it and see it yourself. It knows the
signatures of Stripe, Paddle, GitHub, Slack, Shopify, Lemon Squeezy and Standard Webhooks. **It uses the network** for the one
address you name and writes to that test database. It does not see events in the wrong order or work that fails after the answer.
Without `--count` it cannot see double work and says so.

1. **The probe.** A good event, a changed one, no signature, a wrong secret, an old one, a repeat and five copies at once, against your own test route.
2. **What each sender does.** Seven senders: what is signed, how long they wait, how often they try again and which id to keep. Read on 31 December 2026, with links.
3. **Calls to another service.** Time limits, tries, one key per action and a test for each rule.
4. **MCP tools.** A field before a new tool, limits on every input and a test as an outsider.
5. **Sign-in and checkout traps.** Two authentication methods in one request, overlays per host.
6. **Guides and proof runs.** Each claim proven, documented or untested.

It writes code, tests, proof runs and guide drafts. It never publishes without your go.

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/integrations-engineer-agent
```

It works as a Claude skill and a Claude Code plugin. The routes for ChatGPT, Gemini, Codex, Cursor, GitHub Copilot
and local agents are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add integrations-engineer -- npx -y bhaweshtibrewal-crew --only integrations-engineer-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

You get a first result from what you paste or point at, before any question. Then the skill reads `.crew/profile.md` (shared
by every crew member) and `.crew/integrations-engineer-agent.md` if they exist, asks at most 3 short questions with defaults and offers to
save the answers: which sender and route, the name of the variable with the test secret and a command that counts rows in the test database. Skip any question, or say "reconfigure" later. No secrets are
stored, only environment variable names.

## How it works

1. The skill is one folder: `skills/integrations-engineer-agent/SKILL.md` plus 6 reference files that load only when a step needs them.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is Markdown and two Python scripts (standard library). The probe uses the network, for the one address you name. No binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Never invent facts, numbers or quotes. A sender's limit comes with its link and date.
- Never print a token, client secret or key. Never ask for one in the chat.
- Test mode only. Never point a test at live customers or a live database.
- A tool never shows more than the route behind it would show the same caller. Call the route's handler, never copy it.
- One client-authentication method per token request. Prove each sign-in provider on the real service.
- Checkout is live only after a real overlay opened on that exact host.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "A customer got two confirmation mails for one payment."
- "Receive the payment provider's webhooks safely."
- "Is our Stripe webhook route safe?"
- "Connect our app to our CRM so new sign-ups appear as contacts."
- "Add a field to what our search tool returns."
- "OAuth sign-in for MCP clients fails after the redirect."
- "Write a setup guide for connecting a desktop AI client."
- "Prove that a given client really works with our server, end to end."

## Example prompts

```text
Test our Stripe webhook route at http://127.0.0.1:3000/webhooks/stripe. The test secret is in WEBHOOK_SECRET. Fix what fails and run it again.
Add a webhook route for Paddle to this app. One event must never count twice, even when two copies arrive together. Prove it.
When someone signs up, create a contact in our CRM. Retry safely and never create the same contact twice.
Our list_tasks MCP tool should also return each task's due date. Only members may see it. Make the change and prove an outsider cannot.
```

</details>

<details>
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

Integrations Engineer Agent is one folder in the open Agent Skills format (`skills/integrations-engineer-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install integrations-engineer-agent@bhaweshtibrewal` or copy `skills/integrations-engineer-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/integrations-engineer-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/integrations-engineer-agent
mkdir -p ~/.agents/skills && cp -R integrations-engineer-agent/skills/integrations-engineer-agent ~/.agents/skills/
```

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Integrations Engineer Agent?

Integrations Engineer Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It builds and maintains MCP tools, OAuth sign-in for MCP clients, plugin packages, setup guides and scripted end-to-end checks.

### Is Integrations Engineer Agent a Claude skill?

Yes. Integrations Engineer Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does Integrations Engineer Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does Integrations Engineer Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/integrations-engineer-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can Integrations Engineer Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

### How is Integrations Engineer Agent installed?

Run `npx skills add bhaweshtibrewal/integrations-engineer-agent`. The other routes are under [Install](#install): the Claude Code plugin marketplace, a manual copy or `AGENTS.md`.

### Is Integrations Engineer Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install integrations-engineer-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/integrations-engineer-agent
/plugin install integrations-engineer-agent@integrations-engineer-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/integrations-engineer-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/integrations-engineer-agent
cp -R integrations-engineer-agent/skills/integrations-engineer-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/integrations-engineer-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/integrations-engineer-agent/SKILL.md          the workflow (Agent Skills format)
skills/integrations-engineer-agent/references/       tables, templates and the worked example
skills/integrations-engineer-agent/scripts/          the scripts the skill runs
tests/                            plain-assert tests (python3 tests/run_all.py)
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
python3 tests/run_all.py   # the tests: standard library only
pip install skills-ref && agentskills validate skills/integrations-engineer-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/integrations-engineer-agent/issues/new?template=agent-got-it-wrong.yml&agent=Integrations%20Engineer%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/integrations-engineer-agent/edit/main/skills/integrations-engineer-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Integrations Engineer Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)

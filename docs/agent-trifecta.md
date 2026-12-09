# Agent identities and the lethal trifecta

Last reviewed: 2026-12-09. Linked from
[`agentic-working-agreement.md`](agentic-working-agreement.md), section 3.

The three legs: the agent can read private data, it reads content written by
untrusted people, and it can send data out. An agent with all three can be
told by a stranger to leak what it can read.

| Agent | Private data | Untrusted content | External comms | Identity | Mitigation |
| --- | --- | --- | --- | --- | --- |
| Claude Code implementer (local) | yes: the maintainer's `$HOME`, tokens, connectors | yes, reduced: comments only through `scripts/read_comments.py`, enforced by the `comment_guard.py` hook (Bash, WebFetch, MCP servers named *github*) against habit, not deliberate bypass. A trusted author quoting an untrusted comment still gets its text through, and `gh issue view` still shows an untrusted body | yes: `gh` with scope `repo`, web | `guillelpnz` token, admin | Filtered reader, guard hook and no links (section 3). OPEN: guard `gh issue/pr view` bodies too? A non-admin identity |
| Codex reviewer (local) | yes: the maintainer's `$HOME` | yes: PR diffs | no: read-only sandbox, network off | none | Removes the external-comms leg: read-only sandbox, no network, never posts; the maintainer checks each finding before posting |
| Stop hook (`scripts/stop_gate.py`) | no | no | no | local process | none needed |
| PR reviewer (planned) | no: Actions, no secrets | yes | yes: posts reviews | Actions `GITHUB_TOKEN` | Removes the private-data leg: CI only, no secrets. OPEN: its bot is not a trusted author, so `read_comments.py` drops its reviews; decide before it ships |
| Issue-triage agent (planned) | no: Actions, no secrets | yes: anyone writes issues | yes: labels, comments | Actions `GITHUB_TOKEN` | Removes the private-data leg. Its code refuses `status:*` labels |

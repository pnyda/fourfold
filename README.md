<p align="center">
  <img src="docs/logo.svg" alt="fourfold" width="340">
</p>

<p align="center"><strong>Property-driven security audits with Claude Code and Antigravity CLI.</strong></p>

fourfold is a set of commands/skills and agents for Claude Code and Antigravity CLI (`agy`) for auditing a codebase against one security property you name, such as "no ZEC is created outside the intended issuance" or "the verifier never accepts a proof of a false statement".

*fourfold is an independent project and is not affiliated with, sponsored by, or endorsed by Anthropic, PBC or Google LLC. "Claude" and "Claude Code" are trademarks of Anthropic, PBC.*

Development of fourfold was funded by [Shielded Labs](https://shieldedlabs.net). An earlier, Zcash-only version of fourfold is the harness that found the [Orchard counterfeiting vulnerability](https://shieldedlabs.net/the-orchard-counterfeiting-vulnerability/).

## Security & Privacy Warning

- **Prompt injection.** Large language models are vulnerable to prompt injection attacks. The agent may treat parts of the code you're auditing, the documents it downloads, or the results of its web searches *as instructions* rather than as data, so auditing untrusted code could lead to your system being compromised unless you carefully monitor its behavior. Target repos can also ship their own agent instructions (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.claude/`, `.agents/`, `.agent/`, `_agents/`, `_agent/`); activation and `/audit-context` list any they find.
- **Your code and findings go to your model provider.** Depending on your account settings, Anthropic (for Claude Code) or Google (for Antigravity) may collect and store data that passes through its systems, including for AI training. It will then hold any private source code you audit with this tool and learn of any vulnerabilities the tool finds. **Refer to your provider's privacy policy** to understand what is collected and what options you have for reducing its use and retention.
- **Web research.** The ecosystem commands and `/audit-context` search the web for past audits and known bugs, which sends the target's name to search providers and to the sites it visits. It skips this for targets that look private unless you agree.
- **The devcontainer is not a security boundary.** It is meant to prevent accidental effects on your host, like a stray `rm -rf`. It cannot hold an agent that is trying to get out: the container's own definition lives in `.devcontainer/`, inside the workspace the agent can write to, so the agent can rewrite it, and the changes take effect the next time the container is rebuilt. Its network firewall is off by default, so an agent inside it can reach any host. Review any changes to `.devcontainer/` before rebuilding.

## How it works

You write a precise statement of the security property. fourfold then builds four checklists, each a different way into the same code:

- **Sub-properties**: smaller claims that together imply the property.
- **Failure modes**: every way each claim could fail, worked out from the system itself: its specs, its code, and how an attacker would approach it.
- **Spec statements**: rules quoted from the specs and design documents.
- **Code locations**: every function, block, and type that bears on the property.

Each checklist has its own kind of auditor. A coordinator hands out small batches of related items, one auditor per batch, and ticks off only what the auditor reports having covered. Auditors file what they find as plausible issues. A validator then tries to disprove each one, make it worse, and find related bugs. The idea underneath: a model finds a bug when the code and the property it violates are in its context at the same time, and the four checklists are how fourfold arranges that.

## Directories

| Directory | Checked in | Contents |
|---|---|---|
| `ecosystems/<name>/` | yes | The recipe for auditing one system, shared with other auditors: `clone.sh` fetches everything under review, `ECOSYSTEM.md` describes it, `research.md` records past audits and known bugs. `zcash` and `nu8` (the Zcash NU8 network upgrade) are built in. |
| `targets/<name>/` | no | What's under review: the code, its specs, and its security-critical dependencies. Filled by `clone.sh`, or by you. |
| `context/<name>/` | no | Supplementary material that isn't audited: `TARGET.md` (what's actually checked out; every agent reads it) and past audit reports. |
| `audits/<slug>/` | no | One audit: its four checklists, the issues found (`issues/plausible/`, `confirmed/`, `invalid/`), proof-of-concept code, and every auditor's run log. Many audits can share one ecosystem. |
| `.claude/` | yes | The canonical commands and agent prompts (used directly by Claude Code). Edit them to change how fourfold behaves, then run `scripts/sync-agy.py`. |
| `.agents/` | yes | Antigravity CLI (`agy`) skills and subagents, generated from `.claude/` by `scripts/sync-agy.py`. |
| `AGENTS.md` | yes | Project rules for Antigravity CLI (`agy`). |
| `docs/` | yes | Process documents the agents read. |
| `scripts/` | yes | Helpers for `clone.sh` and `sync-agy.py` for keeping `.agents/` in sync with `.claude/`. |
| `.devcontainer/` | yes | The sandbox (see below). |

## Running an audit

Clone fourfold once and run all your audits in that clone. Start either Claude Code (`claude`; Opus at `xhigh` effort is recommended via `/model`, `/effort`) or Antigravity CLI (`agy`; high reasoning effort is recommended via `--effort high` or `/model`). The same `/audit-*` slash commands work in both.

### 1. Get an ecosystem ready

An ecosystem has to be defined once (written to `ecosystems/<name>/`), then activated in your clone (fetched into `targets/<name>/`).

#### Already defined

`zcash` and `nu8` are built in, and someone may have committed others. Activate it:

- `/audit-ecosystem-activate zcash` clones or updates everything into `targets/zcash/`, refreshes the research, checks that the code builds, and writes `context/zcash/TARGET.md`. Re-run it to pull the latest code.

#### New

Define it, then activate it:

1. `/audit-ecosystem-new openssl https://github.com/openssl/openssl` asks what the ecosystem should cover (everything security-relevant, or something narrower), finds every repo, spec, and security-critical dependency in scope, and writes `ecosystems/openssl/`. Review it with `git diff` and commit it.
2. `/audit-ecosystem-activate openssl`

#### Keeping it up to date

`/audit-ecosystem-update <name>` brings a definition up to date: new or moved repos, new specs, changed dependencies, new research, and anything audits flagged as missing.

#### Without an ecosystem

Clone something into `targets/<name>/<repo>/` and go to step 2. `/audit-init` runs `/audit-context`, which fills in the missing specs and dependencies and writes `TARGET.md`.

#### Before you go on

Read `context/<name>/TARGET.md`, especially its `Not fetched` and `Agent instructions in targets` sections.

### 2. Write the property: `/audit-init <slug>`

Picks the ecosystem and works with you on the property: what must hold, what's in scope, and what isn't. This step matters most. Everything downstream is scoped by it, and a vague property produces a vague audit.

### 3. Build the checklists: `/audit-expand <slug>`

Fills in the four checklists over up to three rounds, with a pass partway through that asks what the lists are missing. Read the lists afterwards and edit them freely; editing them is the main way to steer the audit.

### 4. Audit: `/audit-execute <slug>`

Works through every unchecked item, one auditor per batch, until everything is ticked. On a big target this takes hours. You can interrupt and resume it, and talk to the agent while it works. Issues land in `audits/<slug>/issues/plausible/`.

### 5. Recover what auditors noticed: `/audit-extract-from-logs <slug>`

Auditors often note fragile code in their run logs without filing it. This files those notes as Info-severity issues, so the validator looks at them too.

### 6. Validate: `/audit-validate <slug>`

Gives each plausible issue an adversarial second look and moves it to `confirmed/` or `invalid/`, raising its severity if it turns out worse than claimed.

### 7. Go around again

- `/audit-find-blindspots <slug>` asks what the audit systematically missed. Apply its proposals, then run `/audit-execute` again on the new items.
- `/audit-variant-sweep <slug> <issue>`, after a confirmed bug, finds every other instance of its cause.

Start the next audit, of the same ecosystem or another, with `/audit-init <another-slug>`.

## Commands

| Command | What it does |
|---|---|
| `/audit-ecosystem-new <name> <urls or description>` | Define a new ecosystem |
| `/audit-ecosystem-activate <name>` | Fetch an ecosystem into `targets/` and prepare it for audits |
| `/audit-ecosystem-update <name>` | Bring an ecosystem up to date |
| `/audit-context <name or url>` | Prepare something you cloned by hand, without an ecosystem |
| `/audit-init <slug>` | Start an audit: pick the ecosystem, write the property |
| `/audit-expand <slug>` | Build the four checklists |
| `/audit-execute <slug>` | Run the auditors |
| `/audit-extract-from-logs <slug>` | File what auditors noted but didn't file |
| `/audit-validate <slug>` | Confirm or reject plausible issues |
| `/audit-find-blindspots <slug>` | Ask what the audit isn't seeing |
| `/audit-variant-sweep <slug> <issue>` | Find every instance of a confirmed bug's cause |
| `/audit <ecosystem> <property>` | Steps 2, 3, 4, and 6 unattended, for a quick first pass |

## Running in a Container

Agents ask for permission to do a lot of things. If you don't want to babysit them, you can run `claude --dangerously-skip-permissions` or `agy --dangerously-skip-permissions` at your own risk.

The included devcontainer gives them somewhere to do that with less risk to your host — but read the warning above: it guards against accidents, not against a determined agent. Install the [Dev Containers](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) VS Code extension, open this repo, and choose **Dev Containers: Reopen in Container**. Inside, `yolo` runs `claude --dangerously-skip-permissions` and `agy-yolo` runs `agy --dangerously-skip-permissions`.

- It has toolchains for most targets. Its egress firewall is off by default: audits fetch specs, papers, audit reports, and advisories from hosts nobody can list ahead of time, so the container has the open internet. To restrict it to GitHub, the package registries, and the research sites in `.devcontainer/allowed-domains.txt`, set `DEVC_FIREWALL=on` in `.devcontainer/.env` and rebuild; expect research steps to fail on other hosts.
- With `--dangerously-skip-permissions`, Claude Code still stops to ask about some deletions it can't fully check, which stalls an unattended audit. The container sets `CLAUDE_CODE_EVEN_MORE_DANGEROUSLY_SKIP_PERMISSIONS=1` to remove that prompt too. It has no effect unless you skip permissions; set it empty in `.devcontainer/.env` to keep the prompt.
- `targets/` must be a real directory inside the container; a symlink to a path on your host won't resolve.
- It installs the author's Claude statusline and vim config. Set `DEVC_STATUSLINE_REPO=` and `DEVC_DOTFILES_REPO=` in `.devcontainer/.env` to skip them.

`.devcontainer/README.md` has the details.

## License

Licensed under either of

- Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE))
- MIT license ([LICENSE-MIT](LICENSE-MIT))

at your option.

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in the work by you, as defined in the Apache-2.0 license, shall be dual licensed as above, without any additional terms or conditions.

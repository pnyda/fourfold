---
name: audit-ecosystem-new
description: Create a new ecosystem — a checked-in clone script, description, and research for everything needed to audit a system. Argument is a name, then repo URLs or a description of the system.
---

Create the ecosystem `ecosystems/<name>/`. The arguments passed to this command are the name, then optionally repo URLs or a plain description of the system. If the name is missing, ask for one. If `ecosystems/<name>/` already exists, stop and point the user to `/audit-ecosystem-update <name>`.

An ecosystem is the shareable recipe for auditing a system: `clone.sh` fetches everything under review into `targets/<name>/`, `ECOSYSTEM.md` describes it, and `research.md` records what is already known about it. Your job is to find literally everything the scope calls for. The user often knows only the main repo, and a spec or dependency you miss is one no auditor reads.

## Before starting

Read `docs/TARGET-LOOKUP.md` (the procedure and formats you'll follow) and `scripts/ecosystem-lib.sh` (the helpers `clone.sh` uses).

## Step 1: Ask the scope

Ask the user one question: **"What should this ecosystem cover?"** Offer the default, everything security-relevant to the system: all its repos, all its specs, and every dependency on a security path, at the versions it pins. Or the user can describe something narrower in a sentence, such as "proving systems and circuits, for soundness audits". Record the answer verbatim as **Scope** in `ECOSYSTEM.md`; `/audit-ecosystem-update` reuses it.

If the arguments give no URLs and `targets/<name>/` already holds repos, start from those.

## Step 2: Look everything up

Run L1 to L4 of `docs/TARGET-LOOKUP.md` within the scope: the system and all its repos, its specs, its security-critical dependencies, and research. Clone into `targets/<name>/` as you go when you need to read a repo; `clone.sh` will take over managing it.

## Step 3: Write the ecosystem

- `ecosystems/<name>/clone.sh`, executable: `source "$(dirname "$0")/../../scripts/ecosystem-lib.sh"`, then one `repo`, `doc`, or `rust_deps` line per thing to fetch, grouped and commented as `docs/TARGET-LOOKUP.md` describes, ending with `finish`. Track default branches unless the user asked for pins.
- `ecosystems/<name>/ECOSYSTEM.md`, in the format in `docs/TARGET-LOOKUP.md`.
- `ecosystems/<name>/research.md`, from L4.

## Step 4: Run it

Run `ecosystems/<name>/clone.sh`. Fix the script until it exits 0, or until every remaining failure is something outside your control. List those under **Not fetched** in `ECOSYSTEM.md`.

## Step 5: Report

Tell the user what the ecosystem contains (repo, spec, and dependency counts, plus anything surprising), anything under **Not fetched**, and any agent-instruction files found. They can review the new files with `git diff` and commit them. Next step: `/audit-ecosystem-activate <name>`.

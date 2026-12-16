---
name: audit-context
description: Get something you cloned into targets/<name>/ by hand ready to audit, without defining an ecosystem — fetch its missing specs and dependencies, research it, check it builds, and write context/<name>/TARGET.md. Argument is the directory name under targets/, or a repo URL.
---

Prepare an ad-hoc target: whatever the user cloned into `targets/<name>/`, treated as a one-off ecosystem with no `clone.sh`. `/audit-init` runs this automatically for a hand-cloned target that has no `context/<name>/TARGET.md`.

The argument passed to this command is a directory name under `targets/`, or a repo URL to clone first. If it's empty and only one directory under `targets/` has no `context/<name>/TARGET.md`, use that; otherwise ask.

The user cloned the main repo and probably nothing else. Your job is to notice what an audit needs that isn't there, specs and security-critical dependencies above all, and fetch it.

## Before starting

Read `docs/TARGET-LOOKUP.md`. If `context/<name>/TARGET.md` already exists, refresh it: keep what the user wrote, and fetch whatever is newly missing.

## Step 1: Get the layout right

Each target lives in its own directory, with its repos inside: `targets/<name>/<repo>/`.

- Given a URL, clone it to `targets/<name>/<repo>/`, with `<name>` defaulting to the repo name.
- If a repo was cloned straight into `targets/<name>/` (there's a `targets/<name>/.git`), ask the user whether to move it to `targets/<name>/<name>/`. Nothing depends on it yet, so moving is safe. Leave it where it is if they say no.

## Step 2: Look everything up and fetch it

Run L1 to L5 of `docs/TARGET-LOOKUP.md`, with the default scope (everything security-relevant to the system). Fetch directly, since there's no `clone.sh`:

- Spec repos go to `targets/<name>/<repo>/`.
- Single documents go to `targets/<name>/specs/`.
- Dependencies go to `targets/<name>/deps/<crate>-<version>/`. For Rust, copy from `cargo metadata --locked`; see `rust_deps` in `scripts/ecosystem-lib.sh`.
- Research goes in `context/<name>/research.md`; past audit reports in `context/<name>/docs/`.

## Step 3: Write `context/<name>/TARGET.md`

Use the `TARGET.md` format in `docs/TARGET-LOOKUP.md`, with **Scope** "ad hoc: everything security-relevant to what was cloned into `targets/<name>/`".

## Step 4: Report

Tell the user what was already there and what you added, and anything they should look at: agent-instruction files, version drift, failed builds, items under **Not fetched**, or a target that might be private. They can edit `context/<name>/TARGET.md` directly. If they'll audit this target again or share it, `/audit-ecosystem-new <name>` turns it into an ecosystem.

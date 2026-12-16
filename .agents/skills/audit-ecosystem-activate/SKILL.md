---
name: audit-ecosystem-activate
description: Get an ecosystem ready to audit — run its clone script into targets/<name>/, refresh its research, check it builds, and write context/<name>/TARGET.md. Re-run it to pull the latest code. Argument is the ecosystem name.
---

Activate `ecosystems/<name>/`. If the argument is missing, list the directories in `ecosystems/` and ask which. Activation is mostly mechanical, safe to re-run, and doesn't touch other directories under `targets/` or `context/`.

## Before starting

- Read `docs/TARGET-LOOKUP.md` and `ecosystems/<name>/ECOSYSTEM.md`.
- If an audit of this ecosystem is unfinished (it has unticked items or `issues/plausible/` files), pulling new code will move line numbers under it. Tell the user which audits, and ask whether to go ahead.

## Step 1: Fetch

Run `ecosystems/<name>/clone.sh`. It clones or updates everything into `targets/<name>/` and exits 1 with a list of problems if anything failed. Don't edit the script to work around a failure; record each failure under **Not fetched** and carry on with what's there. Fixing the script is `/audit-ecosystem-update`'s job.

## Step 2: Refresh research

Run L4 of `docs/TARGET-LOOKUP.md`, only for things newer than the date at the top of `ecosystems/<name>/research.md`, plus an OSV query for every dependency version now in `targets/<name>/deps/`. Add new findings to `research.md` and update its date; the user can commit the change. Save new public audit reports in `context/<name>/docs/`.

## Step 3: Build and test

Run L5 of `docs/TARGET-LOOKUP.md`, and scan for agent-instruction files as in L1.

## Step 4: Write `context/<name>/TARGET.md`

Follow the `TARGET.md` format in `docs/TARGET-LOOKUP.md`: `ECOSYSTEM.md`'s content, with the commit of every repo, every dependency version, the build and test results, version drift, agent-instruction files, and everything not fetched.

## Step 5: Report

Tell the user what was fetched or updated, what failed, new research findings, build results, and agent-instruction files found. Next step: `/audit-init <slug>`, which records this ecosystem in the new audit.

---
name: audit-ecosystem-update
description: Bring an ecosystem's clone script, description, and research up to date with upstream, and add anything audits flagged as missing. Argument is the ecosystem name.
---

Update `ecosystems/<name>/`. If the argument is missing, list the directories in `ecosystems/` and ask which. If `ecosystems/<name>/` doesn't exist, point the user to `/audit-ecosystem-new`.

Ecosystems go stale: repos get added, moved, or renamed, organizations change names, new specs and proposals appear, dependencies change, and new audits and advisories get published. Your job is to find all of that, and everything audits have flagged as missing, within the ecosystem's existing **Scope**.

## Before starting

- Read `docs/TARGET-LOOKUP.md` and `scripts/ecosystem-lib.sh`.
- Read `ecosystems/<name>/clone.sh`, `ECOSYSTEM.md`, and `research.md`. The **Scope** line at the top of `ECOSYSTEM.md` bounds this update; don't ask about scope again.
- Read `missing.md` in every audit of this ecosystem (`audits/*/` whose `security-properties.md` names `<name>` as its **Ecosystem**). Each entry is something an auditor needed and couldn't find.

## Step 1: Look everything up again

Run L1 to L4 of `docs/TARGET-LOOKUP.md` within the scope, looking specifically for what has changed: repos that are new, moved, renamed, or archived; specs and proposals not yet listed; dependencies added, removed, or re-pinned in the lockfiles; and research newer than the date at the top of `research.md`. Handle every `missing.md` entry: add what the scope covers, and leave out what it doesn't, saying why.

## Step 2: Edit the ecosystem

Update `clone.sh`, `ECOSYSTEM.md`, and `research.md` in place. Keep what is still right; the user reviews the change with `git diff`, so don't rewrite for its own sake. Remove a repo from `clone.sh` only if it's gone or out of scope. Its directory under `targets/` is left for the user to delete.

## Step 3: Run it

Run `ecosystems/<name>/clone.sh` and fix it until it exits 0, or until every remaining failure is outside your control (listed under **Not fetched**).

## Step 4: Report

Summarize what changed (repos, specs, dependencies, research added or removed) and which `missing.md` entries you handled or left out. The user can review with `git diff` and commit. If an unfinished audit of this ecosystem exists, remind them that re-activating will move its code; then `/audit-ecosystem-activate <name>`.

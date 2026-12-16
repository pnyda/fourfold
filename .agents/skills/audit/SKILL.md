---
name: audit
description: Run a full audit start-to-finish with no further human input. Argument is a free-form description of the property to audit.
---

Run a complete audit of the property described in the user's arguments, from seeding through validation, with no further human input. This is the unattended mode — every stage runs sequentially, and any decision normally prompted of a human (slug, scope questions, seed examples) is decided by you.

If no arguments were provided, stop and ask the user to include a property description.

## Before starting

Pick the ecosystem as in `/audit-init` Step 0, without asking: the one the user's arguments name, or the only one present. If the user's arguments give a repo URL instead, clone it into `targets/<repo>/<repo>/` and prepare it with `.agents/skills/audit-context/SKILL.md`. If `context/<eco>/TARGET.md` is missing, follow `.agents/skills/audit-ecosystem-activate/SKILL.md` (or `.agents/skills/audit-context/SKILL.md` for a hand-cloned target) first. If there's nothing to audit, stop and say so. Then read `context/<eco>/TARGET.md`.

## Step 0: Parse the input

The user's arguments are a free-form description. Extract:

1. **A slug.** Kebab-case, 2–4 words, derived from the property name.
2. **The main property paragraph.** One paragraph stating what must hold, what's in scope, what's out of scope. Write it yourself from the user's description. Include explicit exclusions — the user's input is often under-scoped, so name at least 2–3 things that are adjacent-but-out-of-scope to prevent downstream drift. Since you can't ask, treat test, bench, fuzz, and example code as not audited, except test-only code that can reach a production build (mocks, test feature flags, `cfg` gates that aren't strictly test-only, fixtures or parameters production code loads), and say so under **Out of scope** (unless the user's arguments ask for tests to be audited).
3. **Seed examples.** 5 concrete pattern-level bug/attack examples derived from the user's description or inferred from the property class.

State the slug, property paragraph, and seed examples briefly to the user as one-shot narration — no waiting for input, you proceed immediately after.

## Step 1: Refuse to overwrite

If `audits/<slug>/` already exists, stop and tell the user.

## Step 2: Seed the audit directory

Create the standard structure (follows `/audit-init` output but non-interactively):

- `audits/<slug>/security-properties.md` — an **Ecosystem** line naming `<eco>`, then the property paragraph, `## Sub-properties` header, empty sub-property tree (`properties-enumerator` will populate it during Step 3).
- `audits/<slug>/failure-modes.md` — `# Failure Modes` header, the 5 seed examples as top-level checkbox items.
- `audits/<slug>/spec-statements.md` — `# Spec Statements` header, empty.
- `audits/<slug>/code-locations.md` — `# Code Locations` header, empty.
- `audits/<slug>/dropped.md` — `# Dropped Items` header with the usual note.
- Directories: `issues/{plausible,confirmed,invalid}/`, `runs/{sub-properties,failure-modes,code-locations,spec-statements,organizer}/`.

Read `docs/AUDIT-PROCESS.md` and `docs/GRANULARITY-FLOORS.md` before starting so the seeded failure modes land at the correct granularity.

## Step 3: Expand

Follow `.agents/skills/audit-expand/SKILL.md` for `<slug>`, all of it: the enumerator rounds, the organizer after each round, the mid-loop blindspot pass, and the finalize pass. It already runs without user input; where it would wait for the user, continue instead.

Report item counts and any flagged blind spots. Continue without waiting.

## Step 4: Execute

Follow `.agents/skills/audit-execute/SKILL.md` for `<slug>`, all of it: the batch sizes, the readback labels, mixing batches from all four lists by priority, and recording what auditors report as missing. Don't stop to ask the user; note unanchored findings for Step 6.

## Step 5: Validate

Follow `.agents/skills/audit-validate/SKILL.md` for `<slug>`.

## Step 6: Summary

Report:

- Slug and path to audit directory.
- Final item counts per list.
- Number of confirmed issues (with titles), number of invalid issues.
- Unanchored findings flagged during execution that the user may want to consider for a follow-up enumeration round.
- Concerns enumerators raised about the property paragraph.
- Top-line recommendation: which confirmed issues look most severe; which deserve a `/audit-variant-sweep`; whether the user should run `/audit-extract-from-logs`, a follow-up `/audit-find-blindspots` pass, or hand-edit a list.

## Notes

- No human input is expected at any point after the initial invocation. If a sub-agent returns with a question or error, interpret it as best you can and continue; don't prompt unless genuinely blocked.
- The run may be expensive. User knows.
- Per-stage narration is brief — one or two sentences per stage boundary.
- `/audit` is not resumable: re-running after interruption will refuse to overwrite. To resume, use the individual `/audit-expand`, `/audit-execute`, or `/audit-validate` commands, which are designed to pick up from partial state.

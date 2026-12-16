---
name: audit-find-blindspots
description: Adversarial pass over the audit itself. Asks "what is this audit not seeing?" — produces a markdown report, then walks the user through proposed list additions for confirmation before applying any.
---

Run the blindspot-hunter on `audits/<slug>/`, then walk the user through its proposed list additions. Argument is the audit slug.

## Why this command exists

Every other agent in this framework operates inside the four-list discipline: pick an unticked checkbox, audit that item, file findings anchored to a sub-property. That structure produces consistent reviewable output but it has blind spots — property-statement scope exclusions read more broadly than they were meant to, bugs in seams between lists fall through, adversary classes the property doesn't name don't get hunted, time-class concerns (mid-block, restart paths, activation boundaries) get skipped, and meta-level surfaces (concurrency, build-time, test/production divergence, cross-protocol) don't fit naturally in any of the four lists.

This command is the explicit escape hatch from the framework's scoping discipline. Other agents look *inside* the lists; this one looks *at* the lists, asking what they don't cover.

## Before starting

- Confirm `audits/<slug>/` exists.
- Confirm `audits/<slug>/blindspots/` exists (create if not).

## Step 1: Dispatch the blindspot-hunter

Dispatch `blindspot-hunter` against `audits/<slug>/`. The agent reads:

1. All four list files in full (security-properties, failure-modes, spec-statements, code-locations).
2. The complete `issues/` tree to understand finding density and clustering.
3. A sample of recent run logs to gauge auditor depth.
4. Source code in `targets/<eco>/` it suspects is relevant to a candidate spot.
5. A coverage-scan diff: every source file under `targets/<eco>/` vs every file path in `code-locations.md`.

The agent writes a report at `audits/<slug>/blindspots/<timestamp>.md` containing:

- A summary paragraph.
- **Proposed list additions** (sub-properties, failure-modes, code-locations, spec-statements) — each in a form ready to apply verbatim if confirmed.
- **Discussion**: candidate blind spots that aren't list-shaped (property-paragraph gaps, framework-process observations), lower-confidence candidates, process-level observations.

The agent does NOT modify any list file. It returns to you with the report path.

## Step 2: Walk the user through proposed property-statement revisions (highest leverage)

If the report has a "Proposed property-statement revisions" section, walk the user through each first — the property paragraph is the most consequential artifact and deserves separate attention.

For each PROP-N proposal:

1. **Show the user**: which weakness the agent identified, the existing text being replaced (quoted exactly), the proposed replacement text, and the rationale.
2. **Ask for confirmation**: "Apply this revision? (yes / no / edit)".
   - **yes**: apply the replacement verbatim to `audits/<slug>/security-properties.md`.
   - **no**: skip.
   - **edit**: ask for the corrected revision text, then apply.
3. **Note the structural impact**: a property-paragraph revision affects scope for every downstream agent. Surface this to the user when asking — they may want to think harder than for a list addition.

If no property-statement revisions section exists, skip to Step 3.

## Step 3: Walk the user through proposed list additions

For each proposal under "Proposed list additions":

1. **Show the proposal**: the proposed bullet exactly as drafted, the parent anchor (which list and which heading/parent), the rationale. Be brief — one screen per proposal.

2. **Ask for confirmation**: "Apply this addition? (yes / no / edit)".
   - **yes**: apply verbatim.
   - **no**: skip.
   - **edit**: ask for corrected text, then apply.

3. **Apply or skip**. If applying:
   - For `security-properties.md` and `failure-modes.md`: append to the appropriate parent / section.
   - For `code-locations.md`: append the file entry under the impl-group section, preserving sub-item indentation.
   - For `spec-statements.md`: append the leaf under the appropriate document / section heading.

4. **Track decisions** for the summary at the end.

For "Stale entries — recommend removal" in the code-locations coverage scan: ask the user "Remove? (yes / no)" for each. Removals require the same confirmation (don't auto-delete).

## Step 4: Update the report and summarize

After both confirmation passes, append a section to the same report file:

```markdown
---

## Confirmation pass results (applied <YYYY-MM-DD HH:MM>)

### Property-statement revisions applied
- PROP-1: <one-line summary>
- ...

### List additions applied
- SP-1: <one-line summary>
- ...

### Skipped
- FM-2: <one-line summary> — user said no.
- ...

### Edited and applied
- CL-3: <one-line summary> — user edited the path / sub-items.
```

Tell the user: how many property revisions applied, how many list additions applied, how many skipped, how many edited. Suggest follow-up: if a property revision was applied, the user may want to re-run `/audit-expand` since the new scope might surface items the previous expansion missed. If material code-locations or failure-modes additions were applied, the next `/audit-execute` will pick them up automatically.

## Idempotency

Re-running this command runs a fresh blindspot-hunter pass that produces a fresh report. The agent's coverage-scan output may largely repeat (the codebase hasn't changed) but its open-ended hunt may surface different blind spots based on new issues / list changes since the last run.

## When to run

- **After `/audit-expand` completes**, before `/audit-execute` runs. The lists are at peak completeness from the framework's perspective; this is the right moment to ask what's still missing.
- **After `/audit-execute` plus `/audit-validate` completes**. The issues filed reveal the audit's actual coverage; the report can identify what got systematically under-attended.
- **When the audit is finding fewer issues than expected.** A possible cause is the audit's framing is missing a class — this command can confirm or refute that.
- **After material prompt edits.** Different prompts surface different findings; a blindspot pass can identify what the new prompts still miss.

Multiple runs over the audit's lifetime are cheap and informative — the candidate spots evolve as lists fill in and issues accumulate.

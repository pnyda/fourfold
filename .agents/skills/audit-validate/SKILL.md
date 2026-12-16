---
name: audit-validate
description: Triage plausible issues into confirmed or invalid.
---

Triage issues in `audits/<slug>/issues/plausible/`. Argument is the audit slug.

## Before starting

- Confirm `audits/<slug>/` exists.
- Read `docs/AUDIT-PROCESS.md`, `docs/AVOIDING-FALSE-POSITIVES.md`, and `docs/SECURITY-ISSUE-TEMPLATE.md`.
- List the files currently in `audits/<slug>/issues/plausible/`. If empty, tell the user there is nothing to validate and stop.

## Iteration

The validator does an **adversarial second-look** on each issue: it tries to invalidate, tries to make the bug worse, and tries to find related bugs. The third orientation means the validator may file *new* issues into `plausible/` while processing existing ones; those new issues need their own validation pass.

For each file currently in `issues/plausible/`:

1. Dispatch `issue-validator` with the issue file path and the audit slug. The validator verifies the claim, may escalate severity, may file related-bug issues into `plausible/`, fills in the Validation Information section, and moves the original file to `issues/confirmed/` or `issues/invalid/`.
2. Do not process the next issue until the current one completes — sequencing makes the user's view of progress clear, prevents two validators from filing duplicate related-bug findings, and lets each related-bug filing be visible to the next validator.

After the first pass over `plausible/` completes, **check whether new issues were filed during that pass.** If so, do another pass on the newly-filed issues. Repeat until `plausible/` is empty (no new findings during the most recent pass means the second-look has converged).

Cap at 3 passes total. If the third pass still produces new related-bug filings, surface that to the user — it suggests the auditor under-explored the region and a focused re-dispatch on the original auditor type may be warranted.

After each validator returns, if the issue's Validation Information lists anything under **Missing from targets**, append it to `audits/<slug>/missing.md` (create it with a `# Missing from targets` header): one bullet per item, `- [<run log or agent>] <what> — <why it was needed>; <where it might live>`, skipping items already listed. Mention new entries in your user update; `/audit-ecosystem-update` reads this file.

## After finishing

Summarize to the user:
- How many confirmed, how many invalid (across all passes).
- How many issues had their severity escalated by the validator vs preserved at the auditor's stated severity.
- How many related-bug issues the validator filed (across all passes), and how many of those were themselves confirmed.
- Any issues where the validator flagged uncertainty.
- For each issue confirmed at Critical or High, suggest `/audit-variant-sweep <slug> <issue-file>` to enumerate and classify every instance of its root cause.

`plausible/` should be empty when validate finishes — surface any remaining for human eyes.

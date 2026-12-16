---
name: audit-extract-from-logs
description: Walk the run logs of the named audit; file Info-severity issues for hint-quality observations the auditors recorded but didn't file.
---

Extract hint-quality findings from the run logs of `audits/<slug>/`. Argument is the audit slug.

## Why this command exists

Auditors sometimes record fragility evidence in run-log sections like "Out-of-scope observations" / "Notes" / "Items deferred" / "Ambiguities" but don't file it as an issue — because their prompt told them to file only on the main property, because the observation framed the bug as "future-fragility" not "current bug," or simply because filing thresholds drift. These observations are real findings; the framework's hint-finding principle (`docs/DESIGN-PRINCIPLES.md`) explicitly invites them at severity Info. This command catches the gap.

A triage pass over run logs typically recovers Info-severity hint findings that auditors recorded but never filed, and an adversarial second-look can upgrade some of them by re-checking the original auditor's "currently correct" claim. The post-hoc extraction loop is generative — extracted findings become targets for the next audit.

## Before starting

- Confirm `audits/<slug>/` exists.
- Confirm `audits/<slug>/issues/extracted-from-logs/` exists (create if not).
- Confirm `audits/<slug>/runs/log-extractor/` exists (create if not — the extractor writes its summary here).

## Step 1: Dispatch the log-extractor

Dispatch `log-extractor` against `audits/<slug>/`. The agent walks every run log under `audits/<slug>/runs/`, identifies hint-quality observations the auditors recorded but didn't file, and produces:

1. Issue files in `audits/<slug>/issues/extracted-from-logs/` for each extractable observation.
2. A summary log at `audits/<slug>/runs/log-extractor/<timestamp>.md` listing what was filed, what was surfaced for human review without filing, and what was skipped as already-covered.
3. **Proposed list additions** in the summary log for recurring patterns or repeated file references the agent noticed across multiple run logs that should be enumerated.

The agent re-frames what auditors wrote; it does not invent new analysis. If the auditor's framing isn't substantive enough to support a defensible issue, the agent surfaces the observation in the summary report rather than embellishing.

## Step 2: Walk the user through proposed list additions

Read the summary log the agent wrote. If there's a "Proposed list additions" section, walk the user through each proposal:

1. **Show the proposal**: parent anchor (which list and section), the proposed text, the recurring run-logs that motivated it, and the rationale.
2. **Ask for confirmation**: "Apply this addition? (yes / no / edit)".
   - **yes**: append verbatim to the appropriate list file.
   - **no**: skip.
   - **edit**: ask for the corrected text, then apply.

If there are no proposals (which is common — log-extractor's primary output is issues, not list additions), skip this step.

After the confirmation pass, append a section to the summary log recording which proposals were applied / skipped / edited.

## Idempotency

Re-running this command is safe — the agent checks every existing issue (in `plausible/`, `confirmed/`, `invalid/`, and the `extracted-from-logs/` folder itself) before filing, and skips re-filings. Most re-runs after the first will produce zero or near-zero new filings unless new run logs have appeared since the last extraction.

## When to run

- After `/audit-execute` completes a substantial run and before `/audit-validate`. The extracted issues will go through validation alongside the auditor-filed ones, with the new adversarial-second-look validator escalating any that turn out to be more severe than the auditor framed them.
- After the prompts have been edited materially. Older runs may have been suppressed by stricter prompt wording; re-extracting under the current criteria can surface findings that were stranded.
- Periodically as part of any audit's hygiene — the run logs accumulate value over time.

## After finishing

The agent reports:
- How many issues were filed in `extracted-from-logs/`.
- How many observations were surfaced for human review (not filed).
- How many were skipped as already-filed.
- Notes on patterns: which run logs were rich vs. empty, which auditor types systematically under-file.

If the surfaced-for-review count is high, that's a signal: either the auditor prompts need tightening (auditors are stating concerns without enough specificity to file), or the property paragraph's anchors don't fit common observation patterns. Tell the user they may want to run `/audit-find-blindspots` to surface what's missing — do not auto-dispatch.

Tell the user to run `/audit-validate <slug>` next if they haven't already — the extracted issues benefit from the validator's adversarial second-look, which often escalates Info findings to higher severity when a current exploit path exists.

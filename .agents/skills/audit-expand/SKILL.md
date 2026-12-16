---
name: audit-expand
description: Expand all four enumerated lists in a fixed-point loop (cap 3 rounds), running the organizer after each round.
---

Expand the four lists in `audits/<slug>/` until fixed point or the 3-round cap. The argument is the audit slug; if missing, ask the user for it.

## Before starting

- Confirm `audits/<slug>/` exists. If not, tell the user to run `/audit-init <slug>` first.
- Read `docs/AUDIT-PROCESS.md` and `docs/GRANULARITY-FLOORS.md`.
- Read the **Ecosystem** line at the top of `security-properties.md`. If `context/<eco>/TARGET.md` is missing, follow `.agents/skills/audit-ecosystem-activate/SKILL.md` for it (or `.agents/skills/audit-context/SKILL.md` if there's no `ecosystems/<eco>/`) first.
- Read the current state of all five files: `security-properties.md`, `failure-modes.md`, `spec-statements.md`, `code-locations.md`, and `dropped.md`.

## Round order

Within each round, dispatch the enumerators in this order (not parallel — later enumerators read output from earlier ones in the same round):

1. `spec-statements-enumerator` — extracts verbatim spec content first; depends only on the main property paragraph.
2. `properties-enumerator` — decomposes the main property into sub-properties, informed by the freshly-populated spec content. Running this before code-locations and failure-modes means those two enumerators get a richer sub-property tree as context.
3. `code-locations-enumerator` — finds code relevant to the property, with sub-properties + spec statements available as orientation.
4. `failure-modes-enumerator` — negates spec statements, code-locations entries, and decomposes from sub-properties.

Each enumerator adjusts the balance between primary-source iteration (reading the spec / reading the code / applying the bug taxonomy / decomposing the main property) and pull-iteration (walking the other lists and catching items implied by them) based on the state of the list it owns. On early rounds, primary-source iteration is the bulk of the work; on later rounds, pull-iteration dominates.

## Expansion loop

For each round, up to 3 rounds:

1. Record the current size of each list (count list items / statements / clusters).
2. Dispatch the four enumerators in the order above (spec-statements → properties → code-locations → failure-modes), sequentially.
3. After all four have finished, dispatch the `organizer` agent to reorganize the lists (regroup siblings, split fat categories, merge near-duplicates). The organizer does not add items.
4. Count list items again. Compute total new items added this round across all four lists (ignoring reorganizations, which don't change item count).
5. If total new items < 3, stop — fixed point reached.
6. Otherwise continue to the next round (unless this was round 3).

Report to the user, between rounds, the item counts per list and the net new items added, so they can decide whether to interrupt.

### Mid-loop blindspot pass (after round 2, before round 3)

After round 2 completes — but before checking the fixed-point and deciding whether to run round 3 — run a blindspot pass. The lists have enough content by round 2 that the blindspot-hunter can do meaningful meta-evaluation, and round 3 (if it runs) will then have a chance to incorporate the additions surfaced by the pass.

This pass runs **non-interactively** — unlike the standalone `/audit-find-blindspots`, the mid-loop pass auto-applies every proposal the blindspot-hunter generates. The user reviews the resulting list and property states alongside their normal post-expand review (the four lists are designed to be eyeballed by a human before `/audit-execute` runs against them; that review covers blindspot-applied additions too).

1. Dispatch the `blindspot-hunter` agent against `audits/<slug>/`. It writes a full report at `audits/<slug>/blindspots/<timestamp>.md` containing proposed property-statement revisions, proposed list additions, and discussion of non-list-shaped findings.
2. **Auto-apply every proposed property-statement revision** in the report. Replace the relevant text in `audits/<slug>/security-properties.md` verbatim.
3. **Auto-apply every proposed list addition** in the report. Append to the appropriate list file under the parent anchor the agent specified.
4. Append an "Auto-applied during /audit-expand round 2" section to the same report file listing what was applied, so the user can audit the agent's choices.
5. In the user-facing post-expand summary, surface a count: "Blindspot pass applied N property revisions and M list additions; report at `audits/<slug>/blindspots/<timestamp>.md`. Review before running /audit-execute."

Then proceed with the round-2 fixed-point check (step 5 above). If the blindspot pass added items, the count of "total new items added this round" is *not* updated to reflect them — the blindspot additions are agent-direct and orthogonal to the enumerator's productivity signal. They DO mean round 3 has more material to pull-iterate on.

If round 2 already hit the fixed-point cutoff (< 3 new items) before the blindspot pass, run the blindspot pass anyway. If meaningful additions emerge, that's a signal to run round 3 even if the round-2 enumerator output alone would have stopped the loop.

If the blindspot-hunter found nothing list-shaped to propose, the pass is fast and the loop proceeds unchanged.

After each enumerator returns, if its report lists anything under **Missing from targets**, append it to `audits/<slug>/missing.md` (create it with a `# Missing from targets` header): one bullet per item, `- [<run log or agent>] <what> — <why it was needed>; <where it might live>`, skipping items already listed. Mention new entries in your user update; `/audit-ecosystem-update` reads this file.

## Finalize pass

After the expansion loop terminates, run one final pass in **finalize** mode:

- Dispatch each of the four enumerators with the explicit instruction to review its own list, move out-of-scope or below-floor items to `dropped.md` with a one-line reason, and otherwise leave the file unchanged.

**Finalize is sequential, not parallel.** All four enumerators append to the same `dropped.md` file; parallel dispatches would race on that write. Run them one at a time. Order doesn't matter.

Finalize is always a single pass (no loop).

## After finishing

- Show the user the final item counts per list.
- Tell the user: the lists are now human-editable in `audits/<slug>/`. They should read through each list and hand-edit as needed before running `/audit-execute <slug>`.
- Note any list that grew very little or not at all during expansion — that's a signal to either accept the list as complete, or suspect the enumerator's prompt/context is too narrow. Tell the user they may want to run `/audit-find-blindspots` to surface what's missing, or hand-edit the list. Do not auto-dispatch `/audit-find-blindspots` from this command.

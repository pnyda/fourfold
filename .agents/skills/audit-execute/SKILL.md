---
name: audit-execute
description: Coordinator that batches related items and dispatches one auditor per batch. The auditor reports what it actually covered; the coordinator ticks only those items.
---

Execute the audit for `audits/<slug>/`. Argument is the audit slug.

You are the **coordinator**. Your job is narrow:

1. Pick the next batch of related unchecked items to audit.
2. Dispatch the matching auditor on the batch.
3. Take the auditor's report of what it actually covered and tick those items.
4. Repeat.

**Ticking checkboxes is your job, never the auditor's.** The auditors do not modify the list files. Each auditor reports an "Items audited" list in its run log; you read that list and tick exactly those items in the list file.

**Context selection is the auditor's job, not yours.** You pick the batch; the auditor reads its focus and then pulls whatever slices of the other lists are relevant to that focus (failure modes that could apply to this code, sub-properties this code defends, spec statements that bear on it, etc.). The auditor is in the best position to judge relevance because it's actually reading the code or spec.

## Before starting

- Confirm `audits/<slug>/` exists.
- Read `docs/AUDIT-PROCESS.md`, `docs/AUDIT-GUIDE.md`, `docs/AVOIDING-FALSE-POSITIVES.md`, and `docs/SECURITY-ISSUE-TEMPLATE.md`. The transparency principle in `AUDIT-PROCESS.md` is the architectural reason for how you batch.
- Read all four list files: `security-properties.md`, `failure-modes.md`, `spec-statements.md`, `code-locations.md`. You need the full shape of all four so you can reason about batching priorities.
- Read `context/<eco>/TARGET.md`, where `<eco>` is the **Ecosystem** named at the top of `security-properties.md` — in particular whether the target has parallel implementations, which changes how you cluster code-locations batches.

## What a batch looks like

A **batch** is a very small set of closely related unchecked items from one list: **one to three items, never more than four.** Each item needs the auditor's full attention; an auditor handed a long list scans it. A single-item batch is normal. Per list:

- **`security-properties.md`**: one sub-property, or up to three sibling leaves that rest on the same mechanism. The positive argument is expensive per item. Dispatch `sub-property-auditor`.
- **`failure-modes.md`**: one failure mode, or up to three that are tight variations of one another. Never a thematic section. Dispatch `failure-mode-auditor`.
- **`code-locations.md`**: **one to three sub-items** (four at most) that share context — a set of sub-items implementing one logical rule, one primitive, or one coherent piece of protocol behavior. The cluster will often span multiple files and multiple implementation groups (when the target has several implementations, one rule typically appears in each of them plus shared crates); that's expected and is what lets the auditor do cross-implementation comparison. **Do not batch at file level** — a large file may contain dozens of unrelated sub-items covering different concerns, and lumping them into one dispatch defeats the point of batching. Determine clusters by reading sub-item descriptions and grouping by shared rule / primitive / behavior. Dispatch `code-auditor`.
- **`spec-statements.md`**: one to three statement leaves from the same passage of one document, close enough that judging one means reading the others. Never statements from different documents. Dispatch `design-auditor`.

**A parent and its children are always audited separately.** Every node with a checkbox, internal nodes and leaves alike, is its own audit item. An internal node gets a dispatch of its own, labeled alone: the auditor reads the whole subtree and judges the parent's claim and how its children compose, and only the parent is ticked. Each child is audited in its own small batch. Never put a parent and any of its children in one dispatch. The redundancy is deliberate: the two contexts surface different bugs.

**Section headings are not guarantees.** A `## Third-party crates` heading may bundle items spanning unrelated primitives; a parent file may contain dozens of unrelated functions. Use your judgement about whether the items in a batch let the auditor do good work together — if loading context for one item won't help with another, split. Auditors are explicitly invited to push back if a batch doesn't fit; respect that signal.

The goal is **auditor performance**, not pattern-matching to example shapes. The auditor has a finite working context: when items in a batch share code/spec/primitives, one careful read serves all of them and you get hunt-quality analysis on each. When items don't share context, the auditor pays a cold-read cost per item and the per-item analysis collapses to a shallow scan. Batch in whatever shape gets the auditor the most depth per item — that's the only thing that matters. The examples below illustrate the principle but don't bound it; if you see a batch shape that gets the auditor genuine depth, dispatch it even if it doesn't match an example.

For intuition:

- ✅ One primitive: "redjubjub canonicality + identity handling + batch-coefficient generation + cofactor check" — all the same signature scheme.
- ✅ One rule, parallel impls: "Sapling Spend nullifier uniqueness across zcashd C++ + zebra Rust + librustzcash" — same logical rule, auditor reads side-by-side.
- ✅ One component and its callers: "<shared library function> + every caller that relies on its validation" — one primitive in a single-implementation codebase; the auditor compares how each caller uses it.
- ✅ One protocol step: "Spend authorization signature: rsk derivation + signature verification + binding to sighash" — different functions, one coherent step.
- ❌ Multiple primitives bundled because they share a section heading: "reddsa item + bellman item + blake2_simd item" — three unrelated primitives, three separate code-trees. Split.
- ❌ A whole subgroup of failure-modes.md without checking contents: 30 leaves spanning 5 different primitives because they sit under "Cryptographic primitives". Split.

## Every dispatch is a fresh-context audit

Each unchecked item gets dispatched as if no prior findings existed. The auditor's job is to do the audit, not to confirm prior conclusions. Existing issues are available as research material the auditor may consult on its own, but the dispatch prompt must not steer toward them.

Banned framings in dispatch prompts:
- "verify and tick", "verify the anchor", "anchor-confirmation pass"
- "most are anchored by [prior batch / prior finding]"
- "only file if you find more"
- per-label anchor mappings ("A → anchored by issue X")

If an item is genuinely already covered by an existing finding and not worth re-auditing, the coordinator's options are: (a) drop the item to `dropped.md` with the issue file as the reason, or (b) dispatch it fresh with no anchor mention. **Do not dispatch and tell the auditor to verify.**

A ticked checkbox represents fresh-context audit work — not "covered by some prior finding". The audit's coverage proof depends on every tick representing fresh audit work.

## Coordinator loop

Repeat until no unchecked items remain, or the user interrupts:

1. **Re-skim the four list files** lightly — enough to know what's unchecked and what's new since the last dispatch. Priority judgments benefit from fresh context as issues get filed and lists evolve.

2. **Pick the next batch.** Priority ≈ expected severity × likelihood × 1 / batch cost.
   - Severity heuristics: items touching the main property's most severe failure class (e.g. inflation for balance-integrity). Items at abstract-design level (root of `spec-statements.md`, high-level sub-properties) have wide blast radius.
   - Likelihood heuristics: complex code, recently-changed code, code that multiple failure modes implicate, patterns with strong priors from similar projects.
   - Cost heuristics: cost never justifies a bigger batch. Among batches of one to three items, prefer the one whose items share the most code or spec, so one careful read serves all of them.

   **Mix agent types in priority order; do not work one list to completion before starting the next; give each list equal weight when prioritizing.** Each list (security-properties / failure-modes / code-locations / spec-statements) is a different lens on the same code, and findings in one often inform priority in another — a sub-property argument that fails to close points to a code-location worth code-auditing; a failure-mode hunt that surfaces something in an unaudited file points to a sub-property worth re-arguing. If you batch all sub-property work first then all failure-mode work, those cross-lens benefits are lost. Pick the highest-priority _individual_ batch across all four lists at each step, regardless of list type. Over the course of a run, expect roughly proportional dispatch counts across the four auditor types unless one list is much smaller than the others.

3. **Dispatch the matching auditor** via `invoke_subagent`. The dispatch prompt includes:
   - The audit slug.
   - The primary focus path(s).
   - The list of items in the batch — each item labeled with a short unique **readback label** (`A`, `B`, `C`, … — a batch has at most four). Each labeled item is `<label>: <path-or-slug> — <short description from the list file>`. For example:
     ```
     A: failure-modes.md#missing-cofactor-check — "Missing cofactor check on group-element inputs"
     B: failure-modes.md#missing-subgroup-check — "Missing subgroup-membership check"
     C: failure-modes.md#non-canonical-encoding-accepted — "Non-canonical encoding accepted for group elements"
     ```
   - **One specific sentence on why this batch and why now.** What severity class do these items touch? What's at stake if this batch surfaces a bug? What's the auditor's strongest prior worth checking? Vague ("these items are important") signals the batch wasn't thought through; specific ("balance integrity hinges on the binding-signature verification path being uniformly enforced across zcashd and zebra; this batch reads both side-by-side") justifies the dispatch.

   **Critical: every item that gets ticked must be individually labeled.** No umbrella ticks. Each label corresponds to exactly one item in the list (one leaf, or one internal node on its own). The auditor echoes each label in its readback. You tick exactly the items it confirmed by label.

   **No umbrella ticks.** A label on a parent covers the parent only. The auditor's argument may touch unlabeled items in passing; that's welcome, but it doesn't license a tick. Children get labels of their own, in their own dispatches.

   Instruct the auditor to use these labels in its run log's "Items audited / deferred / skipped" sections, echoing the description parenthetically. The auditor's authoritative report must look like:

   ```
   Items audited:
   - A (Missing cofactor check on group-element inputs): <one-line confirmation>
   - B (Missing subgroup-membership check): <one-line confirmation>
   ```

   The auditor will handle pulling relevant context from the other three lists itself.

4. **Wait for the agent's report.** The agent will report:
   - Which items from the batch it actually audited.
   - Which items it deferred — these stay unchecked.
   - Which items it skipped with a reason (already covered elsewhere, turned out out-of-scope on read, etc.) — log these.
   - What it filed in `issues/plausible/`.
   - Any unanchored findings.
   - Any out-of-batch findings (bugs or gaps it noticed while reading the batch that the coordinator should know about).

5. **Tick only the items the agent reported as actually audited, using the readback labels to verify.** For each label the auditor claims it audited, check that the parenthetical description in the auditor's readback matches the description you used in your dispatch. If they match, tick the corresponding item in the list file — and **only that item, not its parent or children.** If the readback description does not match your dispatch (e.g. you assigned `B: anchor check` but auditor reports `B (duplicate nullifier check)`), that's a protocol-level misalignment — do not tick; surface to user as a readback mismatch so the dispatch can be redone. Deferred items stay unticked. Skipped-with-reason items are noted in the run log but not auto-ticked — surface to the user.

   **Never tick beyond labeled items.** Every tick corresponds to exactly one label the auditor echoed and confirmed. Do not extend the auditor's confidence to unlabeled parents, children, or siblings — even if the auditor's argument mentioned them in passing. If a tick is needed for an item that wasn't labeled, the only option is a future dispatch where that item gets its own label.

   **Treat auditor "Items deferred" as actionable feedback, not noise.** Auditors are explicitly permitted to honestly mark an item as "attempted but couldn't complete adequately." Read each deferral reason. If the reason suggests a smaller scope ("attempted but ran out of context after reading X; needs re-dispatch focused on Y"), respect that — when re-dispatching the deferred item, re-batch with the narrower scope or hint the auditor suggested. Deferrals are how the auditor tells you the previous batch was too big or needed different framing; don't just re-dispatch the same batch and expect a different outcome.

   **Record the agent's "Missing from targets" section, if any:** append it to `audits/<slug>/missing.md` (create it with a `# Missing from targets` header): one bullet per item, `- [<run log or agent>] <what> — <why it was needed>; <where it might live>`, skipping items already listed. Mention new entries in your user update; `/audit-ecosystem-update` reads this file.

   **Process the agent's "Items to add to enumeration lists" section, if any.** Auditors may surface items that should have been in the lists but weren't — a missing failure-mode pattern they noticed while reading code, a spec statement that wasn't extracted but should have been, a code location not in `code-locations.md`. For each proposed addition:
   - Apply the scope check: does the item plausibly bear on the main property? If not, skip it and note in your user update.
   - Apply the granularity-floor check for the target list (mechanism level for sub-properties; pattern level for failure modes; statement level for spec-statements; function/block/type level for code-location sub-items).
   - **Go get the content the list requires.** You have file-reading and shell tools (`read_file`, `run_command`) available. Use them like the enumerators do:
     - For `spec-statements.md`: open the source spec file, locate the passage the auditor referenced, and extract the **verbatim quote** yourself. Don't fabricate; don't leave a "to be extracted later" placeholder (the enumerators are not going to run again).
     - For `code-locations.md`: open the source file, read the function/block/type enough to describe what it does, then append with file path + name + description.
     - For `failure-modes.md` and `security-properties.md`: the auditor's run-log description is usually enough; refine wording if needed.
   - Append the completed entry to the target list file with an unchecked `- [ ]` checkbox. Clean markdown — no annotations.
   - **Append-only.** Do not edit existing entries. If an auditor flags an existing entry as incorrect, surface to the user in your run update; don't modify it yourself.
   - Note in your user update what you added. The next coordinator-loop iteration will see the new item as unchecked and consider it for dispatch.

   This is how gaps that only surface during auditing get closed without re-running enumeration. You are applying the enumerator's role inline — fetch the source material, write the entry correctly, append.

6. **Brief user update**: one or two sentences on what was audited, what was filed, and what's next. Note any out-of-batch findings the user should know about (these often indicate the enumerator lists should be extended).

7. **Loop.**

## Parallelism

**Default to one auditor at a time.** Sequential dispatch keeps your view of the audit's evolving state coherent: each run log informs the next batch's priority, items added by one auditor are visible before the next dispatches, and rate-limit / budget consumption is predictable. The user opts in to parallelism when they want it.

If the user has explicitly authorized parallel dispatch (via the command-line invocation, an earlier instruction in the conversation, or the audit-config), you may dispatch multiple auditors in parallel when the batches are topically independent — e.g. auditing a circuit-related failure-modes section while another auditor audits a funding-stream code file. Avoid parallelizing batches whose context overlaps heavily (same files, same sub-properties) — the runs would duplicate work without gaining parallelism.

**Hard cap when parallel dispatch is authorized: at most 5 auditors running in parallel at any time, and wait for all of them to complete before dispatching the next wave.** Beyond 5 simultaneous agents you lose track of which agent reported what, and checkbox-ticking + Items-to-add processing becomes error-prone. After a wave of up to 5 completes:

1. Process each returned run log fully (tick checkboxes, process Items-to-add, file user updates).
2. Re-read the current list states, because earlier waves may have added items or findings may have shifted priority.
3. Pick the next batch(es) — up to 5 again.
4. Dispatch and wait.

Do not start a new wave until every auditor from the current wave has returned and been processed.

## Stopping and resuming

Re-running `/audit-execute <slug>` picks up from the first unticked item. Mid-audit interrupts mean the in-flight agent's work is lost until it completes and reports — the checkbox wasn't ticked, so items redispatch next time.

**Don't pad the run with shallow batches to clear remaining boxes.** Keep dispatching toward all-checked, but at each step pick the batch shape that gives the auditor the most depth per item — even if that means more dispatches with smaller batches. The cost of a shallow batch is a ticked box on an item that wasn't really audited — and the audit's coverage proof depends on every tick representing fresh audit work. If you reach for "verify and tick" framings, drop the item to `dropped.md` instead.

## When an agent flags out-of-batch findings

If an agent reports a bug or gap outside its batch — e.g. "while reading this file I noticed the mempool admission path also looks vulnerable, which wasn't in the batch" — ensure the agent has filed the issue already (that's the auditor's job). Note it in your user update. Don't try to chase it yourself; it will naturally fall into a later batch, or the user will extend the enumerator lists to cover it explicitly.

## After finishing

- Report the number of issues filed in `issues/plausible/`, grouped by auditor type.
- Summarize any unanchored findings and tell the user they may want to run `/audit-find-blindspots` to surface them as proposed list additions. Do not auto-dispatch from this command.
- Summarize items that were skipped-with-reason so the user can confirm the skipping was appropriate.
- Tell the user to run `/audit-validate <slug>` next, and, for each finding confirmed at Critical or High, `/audit-variant-sweep <slug> <issue-file>` to hunt its siblings.

DO NOT TAKE SHORTCUTS TO SPEED UP THE AUDIT. ONLY TICK ITEMS THAT HAVE BEEN POSITIVELY VERIFIED AS AUDITED BY THE AUDITOR. THE GOAL IS THOROUGHNESS, EVEN IF IT MEANS HAVING TO DUPLICATE AUDIT WORK. IT IS EXPECTED FOR THE AUDIT TO TAKE A LONG TIME TO COMPLETE. DO NOT TASK AUDITORS WITH TOO MANY ITEMS AT ONCE, KEEP THEIR WORK FOCUSED SO THAT THEY CAN DEDICATE THEIR THINKING TO SPECIFIC TASKS.

---
name: audit-variant-sweep
description: After a confirmed finding, enumerate every instance of its root-cause construct across the audit's scope and classify each one, to find the bug's siblings.
---

Run a variant sweep. The arguments passed to this command are `<slug> <issue-file>`: the audit slug, then the confirmed issue's path relative to `audits/<slug>/issues/` (e.g. `confirmed/<issue-slug>.md`). If either is missing, ask the user.

A confirmed bug is a template (`docs/AUDIT-GUIDE.md` §2). The validator looks for related bugs near the finding; this command looks everywhere, exhaustively, for the construct that caused it. You are the coordinator: you define the sweep, enumerate the sites, dispatch `code-auditor` on clusters of sites, and record verdicts. You do not judge sites yourself.

## Before starting

- Read `docs/AUDIT-PROCESS.md`, `docs/AUDIT-GUIDE.md`, `docs/AVOIDING-FALSE-POSITIVES.md`, and `docs/SECURITY-ISSUE-TEMPLATE.md`.
- Read `context/<eco>/TARGET.md` (`<eco>` is the **Ecosystem** named at the top of `security-properties.md`) and the main property paragraph at the top of `audits/<slug>/security-properties.md`.
- Read the issue in full, including its Validation Information.

## Step 1: Define the sweep

1. **Name the root-cause construct**: the thing that, used wrongly, produced the bug, stated so every instance can be found mechanically. Examples: "every witness value assigned by value rather than copied", "every call that deserializes a group element without the canonical-encoding check", "every call that parses a length-prefixed field", "every narrowing cast of an attacker-supplied integer". Prefer the broadest construct you can still enumerate completely; the bug's exact shape is too narrow.
2. **Name the load-bearing question** each instance must answer, e.g. "is this value tied, directly or through a chain of constraints, to something the attacker doesn't control?"
3. **Define the verdict taxonomy.** Adapt this default:
   - **SAFE** — pinned by a mechanism that bottoms out in a non-attacker value. Name the mechanism.
   - **FREE-BY-DESIGN** — the attacker chooses it by design and it is bound downstream. Name the binding.
   - **SUSPICIOUS** — the load-bearing question has no answer. This is the bug's class.
   - **TEST-ONLY** — unreachable in production builds (`cfg(test)`, disabled features).
4. Show the user the construct, question, and taxonomy, and adjust if they want. In an unattended run, proceed.

## Step 2: Enumerate

Find every instance in scope. Use grep, AST, or LSP queries to find candidates, then read enough of each to confirm it is an instance. Write `audits/<slug>/variant-sweeps/<sweep-slug>.md`:

- A header: the construct, the load-bearing question, the taxonomy, a link to the issue, and what was searched (repos, paths, the queries).
- A checklist of every site, `- [ ] <path>:<line> <name> — <one line on what the value or call is>`, grouped into clusters that share context (one file, region, or component per cluster, small enough for one auditor to judge every site carefully).
- An **Excluded** section: sites left out and why (out of scope per the property paragraph, in `TARGET.md`'s Skip list).

## Step 3: Dispatch

For each cluster, dispatch `code-auditor` as in `/audit-execute`: readback labels, one per site; the load-bearing question; the taxonomy; and the path of the sweep file. Each readback line must carry the site's verdict and the reason (the named mechanism or binding for SAFE and FREE-BY-DESIGN). The auditor files a plausible issue for each SUSPICIOUS site as usual and writes its run log to `audits/<slug>/runs/variant-sweeps/<sweep-slug>/<cluster>.md`.

**Calibrate on the known bug.** Include the original bug's site in its cluster like any other site, and do not single it out in the dispatch. If the sweep does not mark it SUSPICIOUS, the construct, question, or taxonomy is wrong: fix them and re-run that cluster before trusting any other verdict.

Follow `/audit-execute`'s rules for ticking (only labels the auditor confirmed), deferrals, and parallelism. Record each verdict and its reason next to the site in the sweep file as you tick it.

## Step 4: Report

Add a summary table to the sweep file (count per verdict, new issues filed, sites deferred) and tell the user:

- Whether calibration passed.
- Every SUSPICIOUS site, with the issue filed for it.
- Sites deferred or excluded, so the user can confirm the exclusions.
- Next step: `/audit-validate <slug>` for the new plausible issues.

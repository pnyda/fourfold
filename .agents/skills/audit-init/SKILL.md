---
name: audit-init
description: Initialize a new audit directory; interactively write the security property paragraph and seed the lists.
---

Initialize a new audit at `audits/<slug>/`. The argument is the slug; if missing, ask the user for one before proceeding.

## Before starting

- Read `docs/AUDIT-PROCESS.md` to understand the overall pipeline.
- Read `docs/GRANULARITY-FLOORS.md` to know what level of detail the seed lists should land at.
- Check whether `audits/<slug>/` already exists. If it does, stop and tell the user — refuse to overwrite an existing audit.

**Do not read any other `audits/<slug>/` directory.** Each audit is fully self-contained. Other audits have different scope, different property statements, and different seed content — reading them risks polluting the scope of this audit with another audit's biases, and is a waste of tokens. The format you need is defined in this command prompt and the docs.

## Step 0: Pick the ecosystem

Each audit runs against one ecosystem: the code under review in `targets/<eco>/`, described by `context/<eco>/TARGET.md`. Several audits can share one ecosystem.

- If the user named one, or only one exists, use it. Otherwise list the candidates (directories in `ecosystems/` and in `targets/`) and ask.
- If `ecosystems/<eco>/` exists but `context/<eco>/TARGET.md` doesn't, follow `.agents/skills/audit-ecosystem-activate/SKILL.md` for it.
- If the user cloned `targets/<eco>/` by hand and there's no `context/<eco>/TARGET.md`, follow `.agents/skills/audit-context/SKILL.md` for it.
- If there's nothing to audit yet, ask what to audit: suggest `/audit-ecosystem-new` for something they'll audit more than once, or a repo URL to clone into `targets/<name>/` and prepare with `/audit-context`.
- If you activated or prepared the ecosystem just now, finish that completely, including its build step, and give the user its report before asking them anything.
- Show the user the **System** paragraph, the build and test result, and anything under **Not fetched**, **Version drift**, and **Agent instructions in targets**, and ask whether it describes what they want audited. Apply their corrections to `context/<eco>/TARGET.md`.

## Step 1: Elicit the security property

Your goal is to help the user write a **precise main security property paragraph**. This is the single most important artifact in the audit — it is the scope boundary every downstream agent will check against. Mediocre property paragraphs silently wreck the audit.

Ask the user the following, **one question at a time**, waiting for each answer before moving on. Don't skip questions even if you think you can infer the answer from prior context.

1. **What security property is this audit trying to protect?** Ask for a short phrase (e.g. "balance integrity", "privacy of shielded transactions", "availability of the full node").

2. **Draft the precise property statement yourself, then ask the user to critique it.** Based on the user's description from Question 1 (and on `TARGET.md` plus your knowledge of how the target system actually works), synthesize a precise property statement in two parts, and present it to the user for critique. Do **not** ask the user to write it. They gave you the intent; your job is the translation into precise language.

   The draft must have this two-part structure:

   - **Property** — start with a **clear short descriptive name** for the property (a noun phrase). If there's a widely-used standard term for this property class in the security literature — "balance integrity", "inflation resistance", "unlinkability", "availability", "authenticity", "unforgeability" — use it; don't invent new terminology when a canonical term exists. Follow the name with **one or two sentences in abstract invariant terms**. State *what must be true* of the system, not *how* the system enforces it. Example shape: "No X is ever Y without Z; the set of W is always conserved; no adversary of class A can cause B." Use the vocabulary of the system's guarantees, not the vocabulary of its implementation mechanisms.

   - **Scope** — one sentence naming the mechanisms that enforce the invariant, prefixed with **"including but not limited to"**. Example: "This audit covers every mechanism in the target's code and specification that bears on the above invariants, **including but not limited to** [list mechanisms the user mentioned or you infer are relevant]." The "including but not limited to" is load-bearing — it tells downstream enumerators the list is illustrative, not closed, so they must still find mechanisms you didn't name. Do not write the scope as a closed enumeration.

   Why the two-part structure: mixing implementation mechanisms into the invariant statement (e.g. "property P holds AND mechanism M is correct AND mechanism N is correct") risks auditors treating unlisted mechanisms as out of scope. The invariant is about what must be true; the scope statement is about what's in bounds for the auditor to look at; they are different.

   Present your draft to the user as: "Here's how I'd formulate this precisely — does this match your intent, or would you adjust?" Apply any corrections they give. If they want the property broader, narrower, or differently worded, revise and present again.

3. **Propose seed examples for the user to critique.** Based on the property and your knowledge of common bug classes in similar systems (drawn from the target's domain — e.g. consensus, cryptographic protocols, ZK circuits and proof systems, P2P networking), propose **5 concrete seed examples of bugs or attacks that would violate this property**. Each should be at the pattern level (not specific line numbers). Present all five at once, and ask: "Do these look right? Add, remove, or adjust any of them." This is a lot lower-friction than asking the user to generate examples from scratch, and the examples are better-grounded in the property class.

4. **Ask about out-of-scope areas.** "Are there any areas that touch this property but should not be audited — e.g. because they're audited separately, assumed sound, or under a different team's remit?" This is more targeted than a generic "what's out of scope" question and produces more useful answers.

   Then ask a second question: **"Should test, bench, fuzz, and example code be audited as items in their own right?"** Offer two answers:
   - **No** (usual for a security audit). Auditors still read tests for context, and test-only code that can reach a production build (mocks, test feature flags, `cfg` gates that aren't strictly test-only, fixtures or parameters production code loads) stays in scope.
   - **Yes.** For when the tests themselves matter, for example to check that every property is actually tested.

   Don't assume an answer; ask it every time.

5. **Proactively spot scope ambiguities and ask about them.** Based on what the user has said about scope and exclusions so far, identify any edges where the scope boundary is fuzzy and ask about them specifically. Example: if the user says "balance integrity covers value flows", ask whether that includes the block-reward schedule and funding-stream splits, or just transaction-level value. Don't ask meta blind-spot questions like "are there blind spots?" — instead, identify specific ambiguities yourself and ask concrete yes/no or clarification questions. Usually 1–3 such questions is enough.

## Step 2: Write the files

Create:

- `audits/<slug>/security-properties.md` — at the top, the property paragraph formatted as labeled sections:
  - **Ecosystem**: `<eco>`, from Step 0. Agents use it to find `targets/<eco>/` and `context/<eco>/TARGET.md`.
  - **Property**: the abstract invariant statement from Step 1.2.
  - **Scope**: the "including but not limited to"-prefixed mechanism list from Step 1.2.
  - **Out of scope**: what the user named in Step 1.4, plus any exclusions that emerged from Step 1.5 clarifications. Always include a line that states the answer to the test-code question, either way: "Test, bench, fuzz, and example code is not audited, except test-only code that can reach a production build (mocks, test feature flags, `cfg` gates that aren't strictly test-only, fixtures or parameters production code loads)." under **Out of scope**, or "Test, bench, fuzz, and example code is audited" as a **Scope** bullet.

  Follow with a `## Sub-properties` header and an empty list — leave the tree empty; the first `/audit-expand` round's properties-enumerator will populate it.
- `audits/<slug>/failure-modes.md` — a `# Failure Modes` header and a checkbox tree seeded from the approved/adjusted examples from Step 1.3. Each example becomes a top-level `- [ ]` checkbox item with a one-sentence description. Convert to pattern level if any example snuck in at instance level.
- `audits/<slug>/spec-statements.md` — empty except for a `# Spec Statements` header.
- `audits/<slug>/code-locations.md` — empty except for a `# Code Locations` header.
- `audits/<slug>/dropped.md` — empty except for a `# Dropped Items` header and a brief note explaining that out-of-scope or below-floor items are recorded here with one-line reasons during `/audit-expand` finalize passes.
- Directories: `audits/<slug>/issues/plausible/`, `audits/<slug>/issues/confirmed/`, `audits/<slug>/issues/invalid/`, `audits/<slug>/runs/sub-properties/`, `audits/<slug>/runs/failure-modes/`, `audits/<slug>/runs/code-locations/`, `audits/<slug>/runs/spec-statements/`, `audits/<slug>/runs/organizer/`, `audits/<slug>/poc/` (proof-of-concept harnesses, one subdirectory per issue).

## Step 3: Read back

Show the user the full contents of `security-properties.md` (the property paragraph is the important thing to confirm) and `failure-modes.md`. Ask them to confirm or point out corrections. Apply any corrections before finishing.

## Step 4: Next step

Tell the user to run `/audit-expand <slug>` when ready. Remind them they can hand-edit any list file at any time — that's the primary steering mechanism.

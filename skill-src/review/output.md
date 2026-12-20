# Writing the Review

Write for the project owner in the user's language, assuming they are returning after hours away and need to decide what to approve, hold, or redirect next.

## The reader test & plain words

Read the first screen as that owner before sending: from it alone they should see the call, what to approve or hold now, and the plain reason. Keep paragraphs to two or three short sentences, keep numbers with their full denominator, and explain each cause once.

- Name variants as `base + what changed` in standard community terms instead of project codes, private metric labels, or commit hashes, and keep end-of-point locators (`runner.py:42`, "Li et al. §3") to a handful across the briefing.
- Never leak internal skill terms ("reader test", "core lever", "pseudo-constraint", "simple rival", "pre-flight attack", "blast radius", "removal counterfactual", "Phase 0").
{{shared/plain-words.md}}
- Skip full worked examples and derivations; trace one concrete case in 2–4 plain lines only when a cause is otherwise opaque, and show an equation only if its exact form is buggy and flips the decision:
  {{shared/equation-discipline.md}}

## Four parts

Phrase headings naturally in the user's language as the owner's own questions:

1. **The call and the snapshot.** One or two plain sentences giving the call and immediate action, followed by a snapshot card in a `text` code block aligned with a long run's delivery map:

   ```text
   Snapshot · branch@head · what was checked
   ──────────────────────────────────────────────────────────────
   Got        | reusable assets and real results on the true target
   Decide     | the 1-2 calls needed now, recommended one first
   Learned    | what changed in our understanding, incl. ruled-out paths
   Spent      | time, compute, or budget used vs. authorized
   Not done   | what did not land and the gap to the true target
   Running    | active jobs and whether to let them finish
   Unchecked  | decisive items not verified
   ```

   Localize labels (拿到了什么 / 请你拍板 / 哪些认识变了 / 花了多少 / 没做成什么 / 在跑什么 / 未核实), **drop rows that do not apply** so the card stays 4–6 single lines, omit any right-hand border, and keep paths and URLs out of the card. On `"what about now?"` follow-ups, list each prior issue inside the card as fixed, papered over, unchanged, or new coupling (真修 / 表面掩盖 / 未动 / 新引入耦合).
2. **What will break or stall the next step.** Only the 1–3 contradictions that change the pending decision: what happens if run as written, primary evidence with its denominator (plus at most one locator), and what it implies. If the current plan already fits cleanly, say so in 2–3 lines and move on.
3. **Which way forward.** Separate **reused foundations** from **the single core lever** (or lay out two clean, mutually exclusive forks when a real trade-off exists). With three or more paths, add a small short-phrase table (putting sentence explanations below it):

   | Path (base + change) | Call | Upside and basis | Main risk or cost |
   | --- | --- | --- | --- |

   For the recommended path (or fork), state what capability the core lever adds, why it beats the strongest simple rival under the same interface and budget, what 1–2 repo couplings must clear first, its primary-source basis (marking untested parts unverified), and the cheapest check that would overturn it. Skip the table when the current plan is already right.
4. **What you need to decide, and what carries over.**
   - **1–2 owner calls:** action, cost, expected artifact/evidence, what result changes course (broken prerequisite vs. falsified route), and your recommendation.
   - **Running jobs & check order:** one line on active jobs, plus `zero-cost replay → minimal production check → single-variable run`.
   - **Worth writing back to project docs:** 1–2 settled conclusions, ruled-out paths, or dropped pseudo-constraints with evidence and *why*.
   - **Handoff after decision:** offer a single-stage prompt once they choose; emit a copy-pasteable block only when asked or confirmed, in the user's language, matching their in-flight choice (no uppercase STOP when a run should finish) and without `[...]` placeholders.

## Diagrams

At most one box diagram in part 2, only when flow, gate overrides, or coupling cannot be followed in prose; use short plain ASCII labels inside boxes.

{{shared/diagrams.md}}

```text
   raw task / request
          │
          ▼
┌───────────────────┐
│ baseline_runner   │  ← ○ mature upstream runner, unchanged
└─────────┬─────────┘
          │ raw outcomes + timeouts
          ▼
┌───────────────────┐
│ timeout_filter    │  ← ★ custom wrapper: drops timeouts before summary
└─────────┬─────────┘
          ├──────────────▶ smoke gate: thinking=off, workers=1 (UNVERIFIED)
          ▼
┌───────────────────┐
│ score_summary     │  ← ★ coupling risk: reports filtered rate as full set
└───────────────────┘
```

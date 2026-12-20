# Writing the Answer

Write in the user's language so a smart reader outside the field follows effortlessly and an agent scanning for technical substance gets exact mechanisms, preconditions, and evidence anchors.

## Plain words

- Never leak internal skill labels ("four questions", "ability source", "genuine increment", "outside snapshot", "claim gap", "removal counterfactual") — say the concrete thing instead ("this ability comes from the pretrained backbone", "the only new part is the reranker").
{{shared/plain-words.md}}
- Include a 1–2 line scope note in Section 1: version, date, venue/tier, checked sources/traction platforms, and any decisive item left unchecked. Put section, figure, table, equation, or link citations beside the facts they support.

## Sections

Use these six reader-question headings in this order, phrased naturally in the user's language (merge or rename sections that do not fit non-paper material while keeping the order):

1. **In one sentence** — what the work actually does in plain words, its single most important new element, and the overall verdict (weighing novelty and practical/community value), plus the short scope line.
2. **What problem does it solve?** — the concrete difficulty, why earlier approaches fell short, and only the background this work needs.
3. **How does it work?** — first the main diagram (`★` added/modified vs. `○` reused/external; add a second diagram only if training vs. inference or two branches differ in a way prose cannot carry), then **one concrete miniature example** followed from input to output (3-number vector, 4-pixel row, sample benchmark task, minimal theorem case, clinical group comparison, or core argument chain), plus one line giving real scale. Walk online operation/inference before training, focus on *input → transform → output → why needed*, and leave comparisons with earlier papers for Section 4.
   - {{shared/equation-discipline.md}} Put evaluation or analysis formulas in Section 5 beside the result they support.
4. **What is actually new?** — a table covering every important claimed contribution, followed by a brief synthesis (including contribution types in Deep Reading):

   | Part | Already existed (closest earlier work) | What this work changed | Lost without this change |
   | --- | --- | --- | --- |

   Note the check basis in column 2 (`Spatia (§3)`, `BM25 (standard)`, `per §2, primary text not rechecked`, or `via survey`). Measure "Lost without this change" relative to that closest earlier work, say plainly when a claim is mostly relabeling or when an undersold piece is the real contribution, and keep popularity out of novelty claims.
5. **Why did the result come out this way — should I believe it?** — main evidence, **manuscript richness and experimental completeness** (fairness of baselines, ablations, scaling/failure analysis, appendix depth vs. thin reporting), 1–3 figure guides in Deep Reading (figure number, where to look, visible pattern/exception; embed images only if the interface renders them), strongest rival explanation, and any verified code, version, or review discrepancy. Raise only caveats that change understanding or reuse.
6. **Is it worth my time, and how would I use it?** — who should read or build on it, grounded in the three value references (experimental/manuscript completeness, open artifacts & empirical lessons, venue tier & age-contextualized traction), transfer preconditions and practical caveats, plus the five integer scores when applicable.

## Diagrams

{{shared/diagrams.md}}

```text
  question
      │
      ▼
┌───────────┐
│ retriever │  ← ○ off-the-shelf BM25 search, unchanged
└─────┬─────┘
      │ top-20 passages
      ▼
┌───────────┐
│ reranker  │  ← ★ new: small model rescores each passage
└─────┬─────┘
      │ top-3 passages
      ▼
┌───────────┐
│ generator │  ← ○ existing LLM writes the answer
└─────┬─────┘
      ▼
   answer
```

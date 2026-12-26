# Writing the Answer

Write in the user's language.

{{shared/plain-words.md}}
- Put the section, figure, table, equation or link beside the fact it supports.

**Match the shape to the task while keeping every reading rule above intact:**
- **Standalone read** (the user wants to read, understand or evaluate a specific paper or article): deliver all **Six parts** and **Diagrams** below within the active profile's length budget.
- **Embedded check in a project, mainline or neighbor discussion** (one or more outside papers are being checked to test novelty, compare setups, borrow a mechanism or rule out a candidate): apply the exact same primary-text verification — rebuild input-to-output mechanics, separate backbone/data-filtering/inference-tool/clock gains, and open deciding ablations or appendices — then **skip the six-part essay and box diagram** unless asked. Report compactly for each paper what the decision needs: real mechanism and preconditions, whether the task/inputs/evaluation clock and denominator actually match, what fair ablations show, exact section/table/code citations, and anything left unchecked in primary text. When three or more papers must be checked at once, use parallel read-only subagents where available and fold their verified facts into the comparison.

## Six parts

Answer these six reader questions in this order, with headings phrased naturally in the user's language. For material that is not a paper, merge or rename parts that do not fit and keep the order.

1. **In one sentence.** What the work does, the most important new element, and the overall verdict on novelty and practical value. Add one line on scope: version, date, venue, what you checked, and anything decisive left unchecked.
2. **What problem does it solve?** The concrete difficulty, why earlier approaches fell short, and only the background this work needs.
3. **How does it work?** Start with the main diagram. Then follow one small example from input to output (a three-number vector, one benchmark task, a smallest theorem case, two patient groups, one argument), saying at each step what it takes, what it does and why it is needed. Say that the example's numbers are made up unless they come from the paper, and add one line on real scale. Leave comparisons with earlier papers for part 4.
   - Show an equation only when the work introduces it, changes it or depends on its exact form. Name it by what it does, define its symbols and plug in the same example's numbers. Put standard formulas into words. Evaluation formulas go in part 5, beside the result they explain.
4. **What is new?** A table of every important claimed contribution, then a short synthesis:

   | Part | Already existed (closest earlier work) | What this work changed | Lost without this change |
   | --- | --- | --- | --- |

   In column 2 note how you know (`Spatia (§3)`, `per §2, primary text not rechecked`, `via survey`). Say so plainly when a claim is mostly a new label, or when an undersold piece is the real contribution.
5. **Why did the result come out this way, and should I believe it?** The main evidence, how complete the experiments are, the strongest other explanation, and any mismatch you confirmed between abstract, tables, code, versions or reviews. Raise only caveats that change how the reader understands or uses the work.
6. **Is it worth my time, and how would I use it?** Who should read it or build on it, what can be reused, and under what conditions.

## Diagrams

Draw diagrams as plain-text boxes inside a `text` code block, so they look the same in any terminal or chat (no Mermaid, HTML or images). One main diagram is enough unless training and use, or two branches, differ in a way prose cannot carry.

- Flow top to bottom in 3–7 boxes, at most 72 columns wide without the notes on the right.
- Use `┌ ─ ┐ │ └ ┘ ├ ┤ ┬ ┴ ┼` and `▼ ▶ ◀`. Split branches with `├───┐` and join side inputs with `──▶` or `◀──┘`. When two boxes share a row, put one note after the rightmost box that covers both.
- Label arrows with what flows along them, with sizes when known.
- Keep text inside boxes to short ASCII labels, because wide characters break the alignment. Explain on the right in the user's language: `← ★ …` for new or changed parts, `← ○ …` for reused or outside parts.
- Before sending, check that every row of a box has equal width, and that the `┬` leaving a box, its `│` and the `▼` entering the next box share a column.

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

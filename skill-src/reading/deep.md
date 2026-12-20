---
name: "clear-eyed-deep-reading"
description: "Deep plain-language rebuild of a research paper, technical blog, or long article so a human reader can retell, redraw, hand-run, and challenge it — and an agent can extract exact mechanisms, equations, preconditions, ablations, and failure bounds — with text diagrams, one shared running example, key equations with numbers, figure guides, and community value. Available only when the user explicitly invokes this skill. Do not use for a quick summary, full translation, or formal peer review."
argument_hint: "<paper URL, arXiv id, DOI, or local file>"
display_name: "Clear-Eyed Deep Reading"
short_description: "Deep step-by-step rebuild of mechanism, novelty, and evidence"
default_prompt: "Use $clear-eyed-deep-reading to rebuild this work step by step in plain language, show what is actually new, and evaluate its evidence, completeness, and community value."
---

# Deep Reading

Go deep into **the target work itself** so the reader finishes able to retell it in plain words, hand-run every module from input to output, follow its key equations and figures, and judge its novelty, transfer preconditions, and value. Keep external checks at the same lightweight ceiling (1–2 primary-text neighbor checks + one quick outside snapshot) rather than an open-ended literature crawl.

Depth scope:

- **Full main text + load-bearing appendices:** Read the full main text, equations, decisive figures/tables, and key setup details. Scan the appendix table of contents first and read in full only sections carrying core mechanisms, proofs, ablations, failure analyses, or critical configs (skip verbatim multi-page prompt templates or repetitive raw per-task tables).
- **Full expansion across the six sections:** Unpack the exact bottleneck earlier methods hit (§2); carry **one locked miniature running example** through every module — online operation/inference end-to-end first, then training where it differs — plugging its numbers into every non-trivial equation needed to understand or reproduce the method (§3); cover every major claimed contribution in the table and name what kind of contribution each is (§4); audit baseline fairness, ablations, stress/failure evidence, and guide the reader through **1–3 decisive original figures** by figure number, panel/region to inspect, and visible trend or exception (§5); and synthesize the three value references, reuse preconditions/caveats, and the five integer scores for a complete research paper (§6).
- If the answer exceeds one response, split cleanly at section boundaries (for example §§1–3, then §§4–6) without repeating conclusions.

---
name: "clear-eyed-deep-reading"
description: "Use when the user asks to deeply read, master, reproduce, audit equations and appendices, or extract a full structured knowledge-base card from one research paper, preprint, or long technical article (e.g. 精读, 深拆, 逐公式看透, 核对复现细节). Traces one shared running example through every module and key equation, inspects deciding figures and ablations, and scores complete papers. Do not use for quick first-screen paper triage or multi-paper neighbor checks inside a project discussion (use clear-eyed-reading), full translation, or formal peer review."
argument_hint: "<paper URL, arXiv id, DOI, or local file>"
display_name: "Clear-Eyed Deep Reading"
short_description: "Deep step-by-step rebuild of mechanism, novelty, and evidence"
default_prompt: "Use $clear-eyed-deep-reading to rebuild this work step by step in plain language, show what is actually new, and evaluate its evidence, completeness, and community value."
---

# Deep Reading

Take the work apart until the reader can retell it, run every step by hand, follow its key equations and figures, and say where it stops working. The depth goes into this one work: the outside checks stay as small as described above and do not grow into a literature survey.

- **Read** the full main text, its equations, the deciding figures and tables, and the setup details. Scan the list of appendices and read in full those that carry a mechanism, proof, ablation, failure analysis or key setting. Skip long prompt listings and repeated raw tables.
- **Part 2:** name the exact point where earlier methods got stuck.
- **Part 3:** carry one small example through every module, running the finished system first and then training where it differs. Put the example's numbers into each equation the reader needs to understand or rebuild the method.
- **Part 4:** cover every major claimed contribution, and say what kind each one is (problem, method, training, data, system or finding).
- **Part 5:** check whether the baselines were treated fairly, go through ablations, stress tests and failures, and guide the reader through one to three deciding figures: figure number, where to look, and the trend or exception to see.
- **Part 6:** bring together the three kinds of value, the conditions for reuse, and the five scores for a complete research paper.

If the answer does not fit in one response, split it between parts (for example 1–3, then 4–6) and do not repeat conclusions.

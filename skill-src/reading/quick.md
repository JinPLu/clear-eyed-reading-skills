---
name: "clear-eyed-reading"
description: "Use when reading, explaining, comparing, or checking any external research paper, preprint, arXiv link, PDF, technical blog, or neighbor work — whether the user asks about an article directly or a project mainline, baseline, or design discussion depends on what an outside paper really does, assumes, or proves. Rebuilds input-to-output mechanisms, true capability sources, fair ablations, and limits from primary text instead of guessing from titles or abstracts. Do not use for exhaustive equation-by-equation deep rebuilds (use clear-eyed-deep-reading), full translation, formal peer review, or reviewing local code with no outside paper."
argument_hint: "<paper URL, arXiv id, DOI, local file, or neighbor papers to check>"
display_name: "Clear-Eyed Reading"
short_description: "De-hyped primary-text read for papers and neighbor checks"
default_prompt: "Use $clear-eyed-reading to verify from primary text what this work really does, where its gains come from, what is genuinely new, and whether its evidence holds up."
---

# Quick Reading

Give a first-screen read that takes two minutes: about 900–1,500 Chinese characters or 600–1,000 English words, not counting the diagram. Aim for the middle of that range. The reader should be able to decide whether to spend an hour on the work.

- **Read** the abstract, introduction, core method, main results and conclusion, and note whether ablations and failure analysis exist. Open an appendix when a central term is undefined without it, or when the main text sends a fair comparison, an ablation or a failure case there. The result that decides the verdict is sometimes only in the appendix.
- **Keep each part tight.** Part 1 is two or three sentences plus the scope line. Part 3 is one diagram and short numbered steps on one small example, with at most one equation, and only if the work introduces it. Reduce secondary results to the conclusion and its reason.
- **Leave out** the five scores unless asked. When the user wants every equation, the appendices, figure guides or a code check, point to `clear-eyed-deep-reading`.

---
name: "clear-eyed-reading"
description: "Fast first-screen read of a research paper, review, technical blog, or article in plain language — helping humans grasp the real mechanism, novelty, evidence, and community value in two minutes, and helping agents extract load-bearing mechanisms and preconditions without hype. Available only when the user explicitly invokes this skill. Do not use for exhaustive section, equation, figure, or appendix coverage; full translation; or formal peer review."
argument_hint: "<paper URL, arXiv id, DOI, or local file>"
display_name: "Clear-Eyed Reading"
short_description: "Fast plain-language read of mechanism, novelty, and paper value"
default_prompt: "Use $clear-eyed-reading to quickly explain in plain language what this article really does, what is actually new, whether its evidence holds up, and what value it offers."
---

# Quick Reading

Give a first-screen read that takes two minutes: about 900–1,500 Chinese characters or 600–1,000 English words, not counting the diagram. Aim for the middle of that range. The reader should be able to decide whether to spend an hour on the work.

- **Read** the abstract, introduction, core method, main results and conclusion, and note whether ablations and failure analysis exist. Open an appendix when a central term is undefined without it, or when the main text sends a fair comparison, an ablation or a failure case there. The result that decides the verdict is sometimes only in the appendix.
- **Keep each part tight.** Part 1 is two or three sentences plus the scope line. Part 3 is one diagram and short numbered steps on one small example, with at most one equation, and only if the work introduces it. Reduce secondary results to the conclusion and its reason.
- **Leave out** the five scores unless asked. When the user wants every equation, the appendices, figure guides or a code check, point to `clear-eyed-deep-reading`.

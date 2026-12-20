---
name: "clear-eyed-reading"
description: "Fast first-screen read of a research paper, review, technical blog, or article in plain language — helping humans grasp the real mechanism, novelty, evidence, and community value in two minutes, and helping agents extract load-bearing mechanisms and preconditions without hype. Available only when the user explicitly invokes this skill. Do not use for exhaustive section, equation, figure, or appendix coverage; full translation; or formal peer review."
argument_hint: "<paper URL, arXiv id, DOI, or local file>"
display_name: "Clear-Eyed Reading"
short_description: "Fast plain-language read of mechanism, novelty, and paper value"
default_prompt: "Use $clear-eyed-reading to quickly explain in plain language what this article really does, what is actually new, whether its evidence holds up, and what value it offers."
---

# Quick Reading

Deliver a fast first-screen read (about 900–1,500 Chinese characters or 600–1,000 English words, excluding the diagram) so a reader grasps the work in two minutes and decides whether to go deeper.

Budget ceiling:

- **Main text + completeness glance:** Read the abstract, introduction, core method, main results table or decisive figure, and conclusion, noting at a glance whether ablations, failure analysis, and substantial appendices exist. Open appendices only if a central main-text concept or metric is undefined without them.
- **Bounded outside checks:** Follow the core limit of 1–2 primary-text neighbor checks plus one quick venue/artifact/traction pass; dig into repo files or later audits only if an immediate red flag could flip the verdict.
- **Tight compression:** Keep Section 1 to 2–3 sentences plus a scope line. In Section 3 use one diagram, short numbered steps (1–2 sentences each, no nested sub-bullets) on one miniature example, and **at most one equation** (only when new/modified and essential). Compress ablations and secondary results into conclusion plus a one-clause reason, give a compact value snapshot in Section 6 without integer scores unless asked, and recommend `clear-eyed-deep-reading` when the user wants full equations, appendices, figure guides, or code verification.

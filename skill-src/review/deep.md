---
name: "clear-eyed-deep-review"
description: "Use whenever the user asks to review, audit, or take stock of an entire project across multiple threads, logs, configs, code paths, and outside papers before a route change, large budget, or multi-day run (e.g. 全局复盘, 深度复查, 梳理现状, 项目走到哪了, 拉通审计最近几轮实验和主线) — even if the same message also asks to fix files or launch runs afterwards, because the review lands read-only first. Rebuilds history, checks raw results and primary sources, and delivers one decision briefing without editing files or stopping healthy jobs. Do not use when the user only asks to write or fix code without asking for a review, for a single PR or short plan check (use clear-eyed-review), or for standalone paper reading."
argument_hint: "<workspace, @conversation threads, or pre-launch architecture>"
display_name: "Clear-Eyed Deep Review"
short_description: "Project-wide read-only audit of threads, code, and route"
default_prompt: "Use $clear-eyed-deep-review to review this project's recent threads, raw results, code and outside references in read-only mode, then give one plain-language briefing that returns to the project's real goal and proposes the next step."
---

# Deep Review

Check deeply, then write one briefing of about 1,500–2,800 Chinese characters or 1,000–1,900 English words, with at most two small tables; the snapshot and a diagram do not count. Aim for the lower half of that range. Working notes and raw output stay out of it.

**Match the effort to the question.** A follow-up or a single plan needs a few direct reads and a short answer, even when it comes through this skill. The steps below are for a question that spans the project.

1. **Rebuild the history.** With local sessions, run `python3 <skill_dir>/scripts/inspect_project.py`: `workspace --repo <repo>`, `index --repo <repo>`, then `digest --threads <ids> --out-dir <folder outside the repo> --follow-refs --include-children`. Otherwise use git history, documents and the threads you were given. Trace how the goal changed and who decided what. A short "go ahead" approves what was on the table, not everything done afterwards. Look at running jobs without touching them.
2. **Collect the evidence.** Read [`references/deep-audit.md`](references/deep-audit.md) for where problems usually hide. Open at least three raw failures, the code and settings that carry the main claims, the project's record of ruled-out ideas, and the primary sources the plan relies on.
3. **Delegate only separate, sizeable reading.** Each subagent costs tokens and returns a summary that drops detail, so work directly when a few reads will do. When threads, code and literature can be read side by side, start two to four together (five at most). Give each one a question, the paths or sources to use, what to return (findings with their location, and what it could not check) and what to leave alone: no edits, live jobs, bulk downloads or comparisons of large binary files. Literature needs web or scholarly search. Routine reading runs well on a cheaper model; keep the hard reasoning yourself.
4. **Get one independent look when the stakes are high,** such as a launch, a large budget or a change of direction. Ask a fresh subagent the neutral question with the evidence paths and without your view, and ask for the strongest counter-evidence. A model from another family catches more, but it sends project material to another vendor, so use one only if the owner or the project's instructions already allow it, read-only and with a time limit.
5. **Write once.** Open the source yourself for every finding that carries the call. Settle disagreements with a quick read-only check. If one subagent stalls after the others are back, finish without it and list its question as unchecked. Late findings go into the briefing, not into a postscript.

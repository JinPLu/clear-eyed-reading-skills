---
name: "clear-eyed-deep-review"
description: "Deep read-only verification and mainline course-correction across multi-thread project discussions, git history, raw failures, codebase coupling, and primary external papers or repos — distilled into a ~1,500–2,800 character plain-language briefing with an ASCII snapshot card, single-lever forward path checked against simple rivals, safe in-flight handling, and durable rationale for the next round. Available only when explicitly invoked. Do not use for quick single-diff checks, standalone paper summaries, or editing code."
argument_hint: "<workspace, @conversation threads, or pre-launch architecture>"
display_name: "Clear-Eyed Deep Review"
short_description: "Deep read-only review of threads, code, and next direction"
default_prompt: "Use $clear-eyed-deep-review to verify project threads, raw failures, code coupling, and primary external priors, then re-anchor the mainline and distill a clear plain-language briefing and next-round options for me."
---

# Deep Review

Ceiling: verify deeply behind the scenes, then distill to about 1,500–2,800 Chinese characters (1,000–1,900 English words) total, with at most two small tables (excluding the snapshot card and optional box diagram). Keep subagent logs and raw dumps in your notes. Read [`references/deep-audit.md`](references/deep-audit.md) first.

- **Genealogy & standing (`~3–6 min` budget):** When local history exists, run `python3 <skill_dir>/scripts/inspect_project.py` (`workspace`, `index`, `digest --follow-refs --include-children`) into an outside scratch folder and check live job status read-only; otherwise reconstruct from git history, docs, and provided threads.
- **Full-denominator & mainline audit:** Trace goal evolution from genesis to `HEAD`, inspect 3–5+ raw failure cases (including visual QC or raw logs), and verify load-bearing code, smoke-vs-prod flags, `stderr`, repo coupling, and primary external sources.
- **Bounded parallel sweep (optional, 2–4 read-only subagents in one turn, max 5):** No multi-GB tensor diffs, full-disk crawls, or live compute jobs. Pick each subagent's model by difficulty versus cost rather than defaulting to your own tier (routine genealogy, code/diff, and external-lookup shards usually run well one or two tiers below you; give external lookups web/scholarly search access; spawn fewer shards if the host cannot set per-subagent models), and re-verify load-bearing claims yourself before writing.

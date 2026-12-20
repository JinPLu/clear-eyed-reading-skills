---
name: "clear-eyed-deep-review"
description: "Project-wide read-only audit and course-correction across multi-thread discussions, git history, raw failure logs, cross-file config/code coupling, and external papers or repos — using bounded parallel verification before distilling one ~1,500–2,800 character briefing with a status snapshot, one focused path forward, safe running-job handling, and takeaways for project docs. Available only when explicitly invoked. Do not use for quick single-PR checks, standalone paper summaries, or editing code."
argument_hint: "<workspace, @conversation threads, or pre-launch architecture>"
display_name: "Clear-Eyed Deep Review"
short_description: "Project-wide read-only audit of threads, code, and route"
default_prompt: "Use $clear-eyed-deep-review to audit our recent project threads, raw failures, code coupling, and external references in read-only mode, then re-anchor the true goal and distill a clear plain-language briefing and next-step options."
---

# Deep Review (Project-Wide or Multi-Thread Audit)

Scope: multi-thread project trajectories, overnight/multi-day sprints, cross-module logs, or major architecture and budget pivots. Ceiling: verify deeply behind the scenes, then distill to about 1,500–2,800 Chinese characters (1,000–1,900 English words) total, with at most two small tables (excluding the snapshot card and optional box diagram). Keep subagent logs and raw dumps in your notes. Read [`references/deep-audit.md`](references/deep-audit.md) first.

- **Genealogy & standing (`~3–6 min` budget):** When local history exists, run `python3 <skill_dir>/scripts/inspect_project.py` (`workspace`, `index`, `digest --follow-refs --include-children`) into an outside scratch folder and check live job status read-only; otherwise reconstruct from git history, docs, and provided threads.
- **Full-denominator & mainline audit:** Trace goal evolution from genesis to `HEAD`, inspect 3–5+ raw failure cases (including visual QC or raw logs), and verify load-bearing code, config/schedule parity, fallback entry whitelists, `stderr`, cross-file coupling, and primary external sources.
- **Bounded parallel sweep (optional, 2–4 read-only subagents in one turn, max 5):** No multi-GB tensor diffs, full-disk crawls, or live compute jobs. Pick each subagent's model by difficulty versus cost rather than defaulting to your own tier (routine genealogy, code/diff, and external-lookup shards usually run well one or two tiers below you; give external lookups web/scholarly search access; spawn fewer shards if the host cannot set per-subagent models). Wait for all spawned subagents to return and re-verify load-bearing claims yourself before drafting one unified briefing — never emit a draft early and tack late findings on as a postscript.

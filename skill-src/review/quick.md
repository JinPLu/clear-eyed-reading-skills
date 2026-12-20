---
name: "clear-eyed-review"
description: "Fast, plain-language, read-only check of a technical plan, PR/diff, single project thread, or follow-up ('what about now?') — anchored on the pending decision and mainline value, opening with an ASCII snapshot card, isolating 1–3 decision-changing contradictions, and proposing a single-lever next step checked against simple baselines and repo coupling. Available only when explicitly invoked. Do not use for multi-thread sweeps, standalone paper summaries, or editing code."
argument_hint: "<plan, PR/diff, @conversation, or follow-up>"
display_name: "Clear-Eyed Review"
short_description: "Fast read-only review to unblock the next project decision"
default_prompt: "Use $clear-eyed-review to run a fast, plain-language, read-only check on this plan, diff, or thread — opening with a status snapshot, isolating decision-changing bottlenecks, and proposing a clean next step before any handoff."
---

# Quick Review

Ceiling: about 700–1,400 Chinese characters (500–950 English words) total, at most one small table (excluding the snapshot card and optional box diagram), readable in two minutes, zero subagents.

- **Optional local snapshot:** With local session stores, you may run `python3 <skill_dir>/scripts/inspect_project.py workspace --repo <repo>` (plus `digest` for one thread) into an outside scratch folder; otherwise inspect the provided material and git repo directly.
- **Focused primary check:** Read 2–3 raw failures or log tails, trace 1–2 decisive code paths, diffs, or config overrides plus direct repo consumers, and verify primary external sources only for the 1–2 bets that could flip the call (marking secondary items `primary source not rechecked`).
- **Follow-up fast path (`"what about now?"`):** Check only new diffs and fresh logs against prior findings; put each prior issue's status inside the top snapshot card, skip unchanged background and diagrams, and report only the 1–3 issues bearing on the next call. Recommend `clear-eyed-deep-review` for multi-thread project sweeps.

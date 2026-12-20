---
name: "clear-eyed-review"
description: "Focused, plain-language, read-only check (~2–4 min, single agent) on one concrete artifact right in front of you — a PR/diff before merge, a single technical plan, one thread, or a 'what about now?' follow-up verifying prior blockers — opening with a one-screen status snapshot, isolating the 1–3 decision-changing issues, and proposing one clean move forward. Available only when explicitly invoked. Do not use for multi-thread project-wide sweeps, standalone paper summaries, or editing code."
argument_hint: "<plan, PR/diff, @conversation, or follow-up>"
display_name: "Clear-Eyed Review"
short_description: "Focused read-only check for one PR, plan, or follow-up"
default_prompt: "Use $clear-eyed-review to run a fast, plain-language, read-only check on this plan, diff, or thread — opening with a status snapshot, isolating the real blockers, and proposing the cleanest next step."
---

# Quick Review (Single Change or Follow-Up)

Scope: one concrete artifact right in front of you — a PR/diff, a single plan, one thread, or a `"what about now?"` follow-up after fixes. Ceiling: about 700–1,400 Chinese characters (500–950 English words) total, at most one small table (excluding the snapshot card and optional box diagram), readable in two minutes, zero subagents.

- **Optional local snapshot:** With local session stores, you may run `python3 <skill_dir>/scripts/inspect_project.py workspace --repo <repo>` (plus `digest` for one thread) into an outside scratch folder; otherwise inspect the provided material and git repo directly.
- **Focused primary check:** Read 2–3 raw failures or log tails, trace 1–2 decisive code paths, diffs, or config overrides plus direct repo consumers, and verify primary external sources only for the 1–2 bets that could flip the call (marking secondary items `primary source not rechecked`).
- **Follow-up fast path & scope boundary:** On `"what about now?"` follow-ups, check only new diffs and fresh logs against prior findings; put each prior issue's status inside the top snapshot card, skip unchanged background and diagrams, and report only the 1–3 issues bearing on the next call. If asked to audit an entire multi-thread project or major route/budget pivot, deliver a crisp triage of the top 1–2 paths within budget and note in one line that full cross-file config and multi-thread coupling checks belong in `clear-eyed-deep-review`.

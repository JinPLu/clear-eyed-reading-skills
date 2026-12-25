---
name: "clear-eyed-review"
description: "Focused read-only check of one concrete thing before the owner acts on it, such as a PR or diff before merge, a technical plan or budget awaiting approval, one thread, or a follow-up on earlier findings. Opens with the call and a one-screen snapshot, explains in plain words what would go wrong, and proposes one next step. Available only when the user explicitly invokes this skill. Do not use for project-wide sweeps across many threads, standalone paper summaries, or editing code."
argument_hint: "<plan, PR/diff, @conversation, or follow-up>"
display_name: "Clear-Eyed Review"
short_description: "Focused read-only check for one PR, plan, or follow-up"
default_prompt: "Use $clear-eyed-review to check this plan, diff or thread in read-only mode, open with the call and a status snapshot, explain in plain words what would go wrong, and propose one next step."
---

# Quick Review

One concrete thing, one pass, no subagents. Keep the answer to about 700–1,400 Chinese characters or 500–950 English words, with at most one small table; the snapshot and a diagram do not count. Aim for the middle of that range, and go over it rather than drop an issue that would block the decision.

- **Read** the whole diff or plan, the code and settings it touches directly, and two or three raw failures or log tails. Check outside sources only for a claim that could flip the call, and mark the others as not rechecked.
- **Local sessions are optional.** If the thread's history matters, `python3 <skill_dir>/scripts/inspect_project.py` can list and digest local sessions: `workspace --repo <repo>`, `index --repo <repo>`, then `digest --threads <ids> --out-dir <folder outside the repo>`.
- **If the request covers a whole project,** say in one line that `clear-eyed-deep-review` goes further. When the owner asks where the project stands and it has a direction file, take stock from that file in the shape given for it; otherwise answer the most pressing decision.

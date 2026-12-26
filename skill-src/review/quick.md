---
name: "clear-eyed-review"
description: "Use whenever the user asks to review, check, critique, audit, or sign off on a branch, PR, diff, plan, budget, or thread before merging, launching, or approving (e.g. 复查, 审一下, 合并前把把关, 看看能不能批, 现在呢) — even if the same message also says to fix or commit bugs found, because a review always runs read-only first so the owner sees the findings before any edit. Opens with the call and a one-screen snapshot, explains what would go wrong, and proposes one next step. Do not use when the user only asks to implement a feature or edit/fix a specific bug without asking for a review, for project-wide multi-thread sweeps (use clear-eyed-deep-review), or for reading outside papers."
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

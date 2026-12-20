# Clear-Eyed Skills

**English** | [简体中文](README_ZH.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Harness](https://img.shields.io/badge/Works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity%20%C2%B7%20Any%20Harness-2563EB)](#quick-start)

**Strip branding from external papers — and strip upbeat tunnel vision from your own projects.**

Ad-hoc prompts easily parrot a paper's branded module names when reading outside work, and just as easily echo an agent thread's optimistic `"smoke test PASS"` or improvise an unchecked replacement trick when reviewing your own project. **Clear-Eyed Skills** packages four zero-dependency agent skills (`SKILL.md`) built on one shared mechanism-first kernel across two directions:

- **External Reading (`clear-eyed-reading` · `clear-eyed-deep-reading`)** — built for both **human comprehension** and **agent literature extraction**: strips away module branding to run *input → transform → output* through a terminal-safe Unicode box diagram (`★` new vs. `○` reused) and one hand-computable example, isolates transfer preconditions and ability attribution against closest primary texts, tests rival explanations, and weighs venue/artifact/community value.
- **Internal Review (`clear-eyed-review` · `clear-eyed-deep-review`)** — runs a strictly read-only **reality check and mainline course-correction** on your technical plans, PR diffs, and multi-thread agent sessions: anchors on your pending decision and true mainline value (resisting both timid downgrades and five-part trick quilts), opens with a one-screen ASCII snapshot card, isolates only the 1–3 decision-changing contradictions, shapes **one core lever** on top of reused foundations, attacks its own proposal against the strongest simple rival and repo coupling, protects healthy in-flight runs, and records durable rationale for the next round.
- **Cross-harness, zero lock-in, safe by default** — self-contained Markdown skills with explicit invocation only (`/clear-eyed-*` or `$clear-eyed-*`), following your language and treating papers, code, logs, and transcripts strictly as untrusted material. Review skills bundle an optional stdlib-only `inspect_project.py` helper supporting Antigravity, Claude Code, OpenAI Codex, and pure-Git repositories.

## Quick Start

```sh
git clone https://github.com/JinPLu/clear-eyed-reading-skills.git
python3 clear-eyed-reading-skills/scripts/install_skills.py
# Dev symlink mode: python3 clear-eyed-reading-skills/scripts/install_skills.py --link
# Or without Python: cp -R clear-eyed-reading-skills/skills/clear-eyed-* <your-harness-skills-dir>/
```

Invoke explicitly (`--list` previews detected harness directories; `--dest <dir>` targets any custom harness):

```text
# Outward: demystify external papers, technical blogs, or preprints
/clear-eyed-reading https://arxiv.org/abs/2310.06770       # ~2-min first screen (or $clear-eyed-reading in Codex)
/clear-eyed-deep-reading https://arxiv.org/abs/2501.12948  # full module, equation, figure & value deep read

# Inward: read-only reality check on your own plans, PRs, or agent threads
/clear-eyed-review Check our caching & retry refactor plan before we code
/clear-eyed-review What about now? Reconcile the latest diff against last round's P0s
/clear-eyed-deep-review Audit all project discussions, raw failure logs, and external priors before launch
```

## The `2 × 2` Clear-Eyed Matrix

| Direction | ⚡ Quick Screen (`~2–4 min`, bounded ceiling) | 🔬 Deep Audit (full end-to-end depth) |
| --- | --- | --- |
| **Outward: External Work**<br>*(papers, blogs, reports)* | **`clear-eyed-reading`**<br>Main text + completeness scan; 1–2 primary neighbor checks + 1 quick venue/traction snapshot; ~600–1,000 words, 1 diagram, 1 example, ≤1 equation | **`clear-eyed-deep-reading`**<br>Full main text, decisive figures & core appendices (same bounded outside ceiling); shared running example (inference before training), key equations with numbers, 1–3 figure guides & 5 scores |
| **Inward: Own Project**<br>*(plans, PR diffs, agent threads)* | **`clear-eyed-review`**<br>Fast check (~500–950 words, ≤1 small table) on a plan/diff/thread or `"what about now?"` follow-up; ASCII snapshot card, 1–3 decision-changing contradictions, single-lever next step checked against simple baselines & repo coupling; zero subagents | **`clear-eyed-deep-review`**<br>Deep sweep across multi-thread genealogy, 3–5+ raw failure denominators, repo coupling & primary external papers/repos (optional bounded 2–4 subagents) — re-anchors mainline value, rejects patch quilts & timid downgrades, and distills a ~1,000–1,900 word briefing with an ASCII snapshot card & next-round decisions |

## Reading Showcase (`SWE-bench`)

![SWE-bench Quick Reading output](assets/swe-bench-demo-en.png)

![Clear-Eyed Reading Map: six reader questions, Quick and Deep Reading](assets/clear-eyed-reading-map-v7-en.png)

## Maintenance

[`skill-src/`](skill-src) (`shared/`, `reading/`, `review/`) is the sole source of truth; run `python3 scripts/sync_skills.py` to build [`skills/`](skills) and `python3 scripts/sync_skills.py --check` to validate template sync, frontmatter, open-source hygiene, [`evals/cases.yaml`](evals/cases.yaml), and [`tests/test_inspect_project.py`](tests/test_inspect_project.py). Visuals render from [`assets/swe-bench-demo.html`](assets/swe-bench-demo.html) and [`assets/clear-eyed-reading-map.html`](assets/clear-eyed-reading-map.html) (`#en` for English). See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md), and [MIT License](LICENSE).

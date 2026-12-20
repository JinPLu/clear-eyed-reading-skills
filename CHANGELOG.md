# Changelog

**English** | [简体中文](CHANGELOG_ZH.md) · [README](README.md)

A short, user-facing history of how **Clear-Eyed Skills** evolved from a paper-reading prompt pack into a `2 × 2` suite for outward reading and inward project review.

---

## [v4.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v4.0.0) — 2026-12-21
*From reading-only to a `2 × 2` Outward Reading + Inward Project Review suite.*

- **New strictly read-only project review skills, cleanly split by scope:**
  - `clear-eyed-review` (**single-change check, ~2 min, single agent**): Sanity-check one PR diff, a single plan, or a `"what about now?"` follow-up after fixes — one-screen status snapshot, 1–3 decision-changing blockers backed by raw logs/code, and one clean move forward without touching a file.
  - `clear-eyed-deep-review` (**project-wide audit, ~5–8 min, parallel checks**): Step back across multi-thread AI sessions, multi-day logs, cross-file config/schedule & whitelist coupling, and major route or budget decisions — combining bounded parallel verification, an optional blind cross-model second opinion (when a second read-only model/CLI is available locally), and zero-cost read-only empirical probes before distilling one unified briefing, protecting healthy running jobs, and listing takeaways for project docs.
- **Upgraded outward reading for both humans and agents:** Preserves the plain-language six-question walkthrough for human readers while guiding research and engineering agents to extract load-bearing mechanisms, preconditions, and boundaries without absorbing branded buzzwords.
- **~35% lighter skills & smoother install:** Slimmed every `SKILL.md` (~2.7k–3.2k tokens) so reasoning stays sharp across long sessions; added an optional zero-dependency read-only `inspect_project.py` helper (Antigravity, Claude Code, Codex, and Git) plus `--link` symlink installation.
- **Renamed to `clear-eyed-skills`:** Unified the repository name, bilingual documentation, and matching terminal showcase visuals for both Reading and Review.

---

## [v3.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v3.0.0) — 2026-12-07
*Paper-centered deep reading, strict speed budgets, and holistic paper value.*

- **Deep Reading refocused on the paper itself:** Reads full main text and selective core appendices, traces one shared example end-to-end (inference before training) through every module and equation, and guides readers through 1–3 decisive figures — while capping outside web lookups so deep reads stay fast and focused.
- **Strict ~2-minute Quick Reading budget:** Keeps fast screens tight (~600–1,000 English words / ~900–1,500 Chinese characters, 1 diagram, 1 compact example, ≤1 equation) so triage never balloons into a full audit.
- **Holistic value check without popularity bias:** Weighs publication venue/tier, experimental completeness, reusable open artifacts, and time-contextualized citations/stars/community traction alongside closest-prior-work novelty.
- **Explicit slash-command support & broader harness discovery:** Added Claude Code explicit invocation metadata (`disable-model-invocation: true`, `argument-hint`), expanded `install_skills.py` auto-discovery, switched default `README.md` to English, and added `SWE-bench` visual demos.

---

## [v2.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v2.0.0) — 2026-09-28
*Six plain reader questions, terminal-native diagrams, and hand-runnable examples.*

- **Six fixed plain-language questions:** Rebuilt outputs around what a reader actually asks (what it does, problem solved, how it works, what is genuinely new, why the result holds or fails, and whether it is worth your time), keeping internal prompt jargon out of answers.
- **Terminal-safe Unicode box diagrams:** Replaced Mermaid with aligned box drawings (`★` new vs. `○` existing) that render cleanly in terminals, IDE sidebars, and Markdown viewers alike.
- **Hand-computable examples & novelty table:** Walked concrete numbers through each step and equation before scaling to real sizes, and added a side-by-side table comparing every claimed contribution against closest prior work.
- **Cross-harness installer & Reading Map:** Added `scripts/install_skills.py` for one-command setup across harnesses and introduced the visual 6-question Reading Map.

---

## [v1.0.0](https://github.com/JinPLu/clear-eyed-skills/releases/tag/v1.0.0) — 2026-08-12
*Initial open-source release.*

- **Quick & Deep paper reading from one shared core:** Launched `clear-eyed-reading` and `clear-eyed-deep-reading` built from a single shared source tree (`skill-src/`) into self-contained, zero-dependency skill folders.
- **Language-neutral & explicit-only by default:** Followed the user's prompt language automatically across agent harnesses, disabled implicit auto-triggering, and shipped bilingual READMEs plus automated validation checks.

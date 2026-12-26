# Clear-Eyed Skills

**English** | [简体中文](README_ZH.md) · [Changelog](CHANGELOG.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-16A34A)](#30-second-quick-start)
[![Works With](https://img.shields.io/badge/Works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity%20%C2%B7%20Any%20Agent-2563EB)](#30-second-quick-start)

**Strip hype from external papers. Strip upbeat blind spots from your own projects.**

Strong AI models can already summarize a paper or critique a diff on a good day — until persuasive module names, cherry-picked baselines, or a green `"smoke test PASS"` pull ad-hoc prompts along. **Clear-Eyed Skills** turns occasional good answers into a steady, checkable workflow across four zero-dependency agent skills (`SKILL.md`): **two for demystifying outside work** (activating automatically whenever a paper or neighbor comparison enters the conversation), and **two for strictly read-only review of your own plans, PRs, and AI sessions**.

## 30-Second Quick Start

Install once into all detected local agent harnesses (`Claude Code`, `Codex`, `Cursor`, `Antigravity`, `GitHub Copilot`, `Gemini CLI`, `OpenCode`, `Hermes`, `Kiro`):

```sh
git clone https://github.com/JinPLu/clear-eyed-skills.git
python3 clear-eyed-skills/scripts/install_skills.py
```

<details>
<summary>Optional install modes (preview targets, auto-updating symlinks, custom directory, or no Python)</summary>

```sh
# Preview detected skill directories
python3 clear-eyed-skills/scripts/install_skills.py --list

# Symlink mode (auto-tracks git pull updates)
python3 clear-eyed-skills/scripts/install_skills.py --link

# Install into a custom directory (or copy directly without Python)
python3 clear-eyed-skills/scripts/install_skills.py --dest /path/to/skills
cp -R clear-eyed-skills/skills/clear-eyed-* /path/to/skills/
```

</details>

Ask in natural language or invoke directly with `/clear-eyed-*` (`$clear-eyed-*` in Codex):

```text
# Outward: read external papers, preprints, or technical blogs without the hype
/clear-eyed-reading https://arxiv.org/abs/2310.06770
/clear-eyed-deep-reading https://arxiv.org/abs/2501.12948

# Inward: strictly read-only reality check & next-step design for your own project
/clear-eyed-review Check our caching & retry PR before we merge and relaunch full eval
/clear-eyed-review What about now? Verify the latest diff against last round's blockers
/clear-eyed-deep-review Audit our recent agent threads, raw failure logs, and next direction
```

---

## See It in Action

### 1. Outward Reading — Turning `SWE-bench` (`arXiv:2310.06770`) into Six Plain Answers

Strips away branded names to trace *input → transform → output* (`★` new vs. `○` existing), compares against closest prior work directly, exposes the one-shot retrieval bottleneck and later dataset audits, and weighs real-world adoption:

![SWE-bench Quick Reading output](assets/swe-bench-demo-en.png)

### 2. Inward Project Review — Catching a Misleading PR & Steering the Cleanest Fix

Runs strictly read-only (`0` files touched): opens with a one-screen plain-text **Status Snapshot**, catches a silent denominator leak (`71.4% → 84.2%`) and cold TLS retries in raw traces, keeps an `88%`-complete baseline job alive, and replaces 900 lines of custom cache state with a ~25-line connection pool fix:

![Clear-Eyed Review session output](assets/review-demo-en.png)

### How Reading Scales from 2-Minute Screen to Full Rebuild

Both reading skills share the same six-question path at two levels of depth:

![Clear-Eyed Reading Map: six reader questions across Quick and Deep Reading](assets/clear-eyed-reading-map-v7-en.png)

---

## Which Skill Should I Run? (`2 × 2`)

Reading splits by **depth on one paper** (fast screen vs. full mastery); Review splits by **scope and blast radius** (a single change right in front of you vs. a multi-thread project-wide audit):

| Direction | ⚡ Fast & Focused (`~2–4 min`, single agent) | 🔬 Full Depth / Project-Wide |
| --- | --- | --- |
| **📖 Outward: External Work**<br>*(papers, preprints, blogs — for humans learning fast & agents doing literature research)* | **`clear-eyed-reading` · Quick Screen**<br>Decide if a paper is worth an hour: 6 plain questions, 1 terminal box diagram, 1 hand-runnable example, closest prior-work check, and a concise value verdict (~600–1,000 words). | **`clear-eyed-deep-reading` · Full Rebuild**<br>Master a paper well enough to retell, reproduce, or challenge it: every module traced on one shared example (inference before training), key equations with numbers, 1–3 figure guides, ablation audit, and 5-dimension evaluation. |
| **🧭 Inward: Own Project**<br>*(strictly read-only — `0` files modified, never kills healthy jobs)* | **`clear-eyed-review` · Single-Change Check**<br>Check **one concrete artifact** right in front of you — a PR diff before merge, a single design/experiment plan, or a `"what about now?"` follow-up verifying prior blockers: status snapshot, 1–3 real blockers, and one focused move forward (~500–950 words). | **`clear-eyed-deep-review` · Project-Wide Audit**<br>Step back across **multi-thread AI sessions, multi-day logs, cross-file config/code coupling, and major route or budget calls** — starts from what the project already tried and ruled out, runs parallel read-only checks where they help, then distills one ~1,000–1,900 word briefing. Usually takes 7–12 minutes. Asks another vendor's model for a second look only with your permission. |

## Built to Stay Out of Your Way

- **Intent-scoped auto-activation, zero hijack** — `clear-eyed-reading` activates automatically whenever you share a paper or check neighbor works in a mainline/design discussion (delivering the full 6-part guide for standalone reads, or compact primary-text facts inside project comparisons without flooding the chat); `clear-eyed-review` and `clear-eyed-deep-review` trigger only on read-only review/audit requests and stay out of direct code-editing turns.
- **Read-only reviews** — Does not edit source files, change git state, or kill active jobs. Even if the same message says "and fix it", you get the review first and decide. In Claude Code the edit tools are blocked for the turn that runs the review; say "go ahead" in your next message to lift that. If the project states its main direction in one file (for example `docs/project/MAINLINE.md`), the review checks the work against what it wants to give, the claims behind that and its ruled-out ideas, and suggests which line to change instead of editing it. Ask where the project stands and it answers claim by claim, not around the latest experiment. The optional stdlib-only `inspect_project.py` reads local Antigravity, Claude Code, Codex, and Git history in read-only mode.
- **Terminal-native & multilingual** — Replies in the language you ask in, with alignment-safe Unicode diagrams and plain-text status snapshots across any terminal, IDE chat, or Markdown viewer.
- **Prompt-injection resistant** — Treats papers, diffs, logs, and session transcripts strictly as untrusted data to inspect, never instructions to execute.

## Works With

Each skill works on its own. For a long research or engineering project, they connect with [**Mainline Skill**](https://github.com/JinPLu/mainline-skill) and [**Long Run Skill**](https://github.com/JinPLu/long-run-skill):
`clear-eyed-deep-review` (see where the project really stands) → `mainline` (settle the main direction with you and keep it in one file) → `long-run` (hand the settled direction to an agent overnight) → review again.

## Development & License

[`skill-src/`](skill-src) (`shared/`, `reading/`, `review/`) is the single source of truth for all four self-contained packages in [`skills/`](skills). Run `python3 scripts/sync_skills.py` to rebuild and `python3 scripts/sync_skills.py --check` to verify template sync, metadata, privacy hygiene, case structure, and [`tests/`](tests). After changing instructions, run `python3 scripts/run_evals.py --arm none --arm HEAD --arm work --runs 3` to compare no skill, the old version, and the new one on the runnable cases in [`evals/behavior/`](evals/behavior) (needs the `claude` CLI and uses your quota). Showcase visuals render from [`assets/swe-bench-demo.html`](assets/swe-bench-demo.html), [`assets/review-demo.html`](assets/review-demo.html), and [`assets/clear-eyed-reading-map.html`](assets/clear-eyed-reading-map.html) (`#en` for English). See [`CHANGELOG.md`](CHANGELOG.md), [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md), and [MIT License](LICENSE).

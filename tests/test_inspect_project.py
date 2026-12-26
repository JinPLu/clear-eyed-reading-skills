#!/usr/bin/env python3
"""Unit tests for skill-src/review/scripts/inspect_project.py (zero external dependencies)."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = ROOT / "skill-src" / "review" / "scripts" / "inspect_project.py"

spec = importlib.util.spec_from_file_location("inspect_project", SCRIPT_PATH)
assert spec and spec.loader
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class InspectProjectUnitTests(unittest.TestCase):
    def test_unpack_arg_strips_json_double_encoding(self) -> None:
        self.assertEqual(mod.unpack_str('"/workspace/demo/SKILL.md"'), "/workspace/demo/SKILL.md")
        self.assertEqual(os.path.basename(mod.unpack_str('"/workspace/demo/SKILL.md"')), "SKILL.md")
        self.assertEqual(mod.unpack_str('"list"'), "list")
        self.assertEqual(mod.unpack_arg('{"project":"demo"}'), {"project": "demo"})
        self.assertEqual(mod.count_git_mutations("python3 - <<'PY'\ndraft = 'did not run git commit'\nPY"), (0, 0))
        self.assertEqual(mod.count_git_mutations("git status && git -C /tmp/r commit -m 'fix' && git push"), (1, 1))

    def test_extract_conv_mentions_ignores_placeholders(self) -> None:
        t2id = {"real design thread": "11111111-2222-3333-4444-555555555555"}
        sample = (
            'Example syntax @[conversation:"..."] should be ignored, '
            'while @[conversation:"Real Design Thread"] and '
            "conversation://aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee resolve cleanly."
        )
        refs = mod.extract_conv_mentions(sample, t2id, self_id="00000000-0000-0000-0000-000000000000")
        self.assertEqual(
            refs,
            [
                "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
                "11111111-2222-3333-4444-555555555555",
            ],
        )

    def test_claude_preserved_segment_counts_only_new_tool_ids(self) -> None:
        def call(uid, name, **args):
            return {"type": "tool_use", "id": uid, "name": name, "input": args}

        def result(uid, content, error=False):
            return {"type": "tool_result", "tool_use_id": uid, "content": content, "is_error": error}

        def message(role, *blocks):
            return {"type": role, "message": {"model": "demo", "content": blocks}}

        calls = message(
            "assistant",
            {"type": "text", "text": "Checking the plan."},
            call("r1", "Read", file_path="/demo/plan.md"),
            call("b", "Bash", command="git commit -m test && git push"),
            call("a", "Agent", description="audit"),
            call("g", "mcp__serverpilot__gpu_apply"),
            call("q", "AskUserQuestion", questions=[{"question": "Proceed?"}]),
        )
        results = message(
            "user",
            result("b", "failed", error=True),
            result("r1", [{"type": "text", "text": "读" * 10_000}]),
            result("q", "Stop here"),
        )
        boundary = {
            "type": "system", "subtype": "compact_boundary",
            "compactMetadata": {"trigger": "auto", "durationMs": 1250, "preTokens": 170000,
                                "preservedSegment": {"headUuid": "first", "tailUuid": "last"}},
        }
        rows = [
            calls, results, boundary, calls, results,
            message("assistant", calls["message"]["content"][1], call("r2", "Read", file_path="/demo/plan.md")),
            message("user", result("b", "failed", error=True), result("r2", "读" * 9999)),
            message("user", result("q", "Stop here"), {"type": "text", "text": "New instruction"}),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "demo" / "abcdef12.jsonl"
            path.parent.mkdir()
            path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            stats, events = mod.parse_claude_jsonl(path, build_events=True)
            self.assertEqual(stats["tool_calls"], 6)
            self.assertEqual(stats["error_steps"], 1)
            self.assertEqual(stats["subagent_calls"], 1)
            self.assertEqual(stats["git"], {"commit": 1, "push": 1})
            self.assertEqual(stats["gpu"], {"apply": 1, "release": 0, "queue": 0})
            self.assertEqual(stats["user_turn_count"], 2)
            self.assertEqual(stats["correction_count"], 1)
            self.assertEqual(stats["models"], {"demo": 2})
            self.assertEqual(stats["compactions"], 1)
            self.assertEqual(stats["compact_duration_ms"], 1250)
            self.assertEqual(stats["max_pre_compact_tokens"], 170000)
            self.assertEqual(stats["large_tool_outputs"], 1)
            self.assertEqual(stats["large_tool_outputs_top3"], {"Read": 1})
            self.assertEqual(stats["repeated_reads"], 1)
            self.assertEqual(stats["repeated_reads_top3"], {"plan.md": 2})
            timeline = "\n".join(events)
            for marker in ("Checking the plan.", "Bash(", "Agent(", "TOOL_ERROR]", "USER_CHOICE]"):
                self.assertEqual(timeline.count(marker), 1, marker)
            self.assertEqual(timeline.count("Read(plan.md)"), 2)
            self.assertEqual(stats["max_step_index"], 7)
            _, sliced = mod.parse_claude_jsonl(path, min_step=3, build_events=True)
            self.assertEqual(len(sliced), 2)
            self.assertIn("step=5 ", sliced[0])
            self.assertIn("New instruction", sliced[1])

            env = {**os.environ, "CLAUDE_PROJECTS_DIR": str(root)}
            cli = [sys.executable, str(SCRIPT_PATH)]
            index = root / "index.json"
            idx = subprocess.run(cli + ["index", "--harness", "claude", "--workspace", "demo", "--out", str(index)],
                                 env=env, capture_output=True, text=True, check=True)
            thread = json.loads(index.read_text(encoding="utf-8"))["threads"][0]
            self.assertEqual(thread["repeated_reads_top3"], {"plan.md": 2})
            self.assertEqual(thread["large_tool_outputs_top3"], {"Read": 1})
            dig = subprocess.run(cli + ["digest", "--harness", "claude", "--threads", path.stem, "--out-dir", str(root)],
                                 env=env, capture_output=True, text=True, check=True)
            header = (root / "01_abcdef12.txt").read_text(encoding="utf-8").split("Anchor note:")[0]
            for output in (idx.stdout, dig.stdout, header):
                for signal in ("compactions=1", "compact_time=1.25s", "large_outputs>=10k=1", "repeated_reads=1"):
                    self.assertIn(signal, output)
            self.assertIn("max_pre_compact_tokens=170000", header)
            self.assertIn("plan.md", header)

    def test_claude_idless_tools_and_top_three(self) -> None:
        rows = [
            {"type": "system", "subtype": "compact_boundary", "compactMetadata": {"durationMs": ms, "preTokens": n}}
            for ms, n in [(200, 400), (300, 250)]
        ]
        for i in range(1, 6):
            for j in range(i):
                uid = f"{i}-{j}"
                name = "Read" if i == 5 else f"tool{i}"
                rows.extend([
                    {"type": "assistant", "message": {"content": [
                        {"type": "tool_use", "name": name, "id": uid},
                        {"type": "tool_use", "name": "Read", "input": {"file_path": f"/a/{i}.py"}},
                    ]}},
                    {"type": "user", "message": {"content": [
                        {"type": "tool_result", "tool_use_id": uid, "content": "x" * 10000},
                        {"type": "tool_result", "is_error": True, "content": "bad"},
                    ]}},
                ])
        rows.append({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Read", "input": {"file_path": "/b/1.py"}},
        ]}})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "session.jsonl"
            path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            stats, _ = mod.parse_claude_jsonl(path)
        self.assertEqual(stats["compactions"], 2)
        self.assertEqual(stats["compact_duration_ms"], 500)
        self.assertEqual(stats["max_pre_compact_tokens"], 400)
        self.assertEqual(stats["tool_calls"], 31)
        self.assertEqual(stats["error_steps"], 15)
        self.assertEqual(stats["repeated_reads"], 4)
        self.assertEqual(stats["repeated_reads_top3"], {"5.py": 5, "4.py": 4, "3.py": 3})
        self.assertEqual(stats["large_tool_outputs"], 15)
        self.assertEqual(stats["large_tool_outputs_top3"], {"Read": 5, "tool4": 4, "tool3": 3})

    def test_antigravity_checkpoint_and_full_tool_output(self) -> None:
        read = {"type": "PLANNER_RESPONSE", "tool_calls": [{"name": "read_file", "args": {"Path": '"/a/file.py"'}}]}
        rows = [read, {"type": "GENERIC", "truncated_fields": ["content"], "content": "..."},
                {"type": "CHECKPOINT"}, read, {"type": "GENERIC", "content": "short"}]
        with tempfile.TemporaryDirectory() as tmp, patch.object(mod, "AGY_ROOT", Path(tmp)):
            logs = Path(tmp) / "brain" / "demo" / ".system_generated" / "logs"
            logs.mkdir(parents=True)
            path = logs / "transcript.jsonl"
            path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            (logs / "transcript_full.jsonl").write_text('{}\n' + json.dumps({"content": "x" * 10000}), encoding="utf-8")
            stats = mod.scan_agy_transcript_stats(path)
            self.assertEqual(stats["compactions"], 1)
            self.assertEqual(stats["compact_duration_ms"], 0)
            self.assertEqual(stats["max_pre_compact_tokens"], 0)
            self.assertEqual(stats["large_tool_outputs_top3"], {"read_file": 1})
            self.assertEqual(stats["repeated_reads_top3"], {"file.py": 2})
            digest, _, _ = mod.format_agy_digest("demo", "title", {}, {}, {}, None, None, 100, 100)
            for signal in ("compactions=1", "large_outputs>=10k=1", "repeated_reads=1"):
                self.assertIn(signal, digest)
            self.assertNotIn("compact_time=", digest)

    def test_codex_compaction_events_and_tool_traffic(self) -> None:
        rows = [
            {"type": "response_item", "payload": {"type": "function_call", "call_id": "c", "name": "read_file",
                                                 "arguments": json.dumps({"path": "a.py"})}},
            {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "c", "output": "x" * 10000}},
            {"type": "compacted", "payload": {"message": "summary"}},
            {"type": "event_msg", "payload": {"type": "context_compacted"}},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rollout.jsonl"
            path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            info = {"title": "demo", "cwd": "", "rollout_path": str(path)}
            stats, _ = mod.parse_codex_thread("demo", info, None)
            self.assertEqual(stats["compactions"], 2)
            self.assertEqual(stats["large_tool_outputs_top3"], {"read_file": 1})
            digest, _ = mod.format_codex_digest("demo", {"demo": info}, {}, None, None, None, 100, 100)
            self.assertIn("compactions=2", digest)
            self.assertIn("large_outputs>=10k=1", digest)

            # History takes precedence over the fallback rollout, without counting both.
            history = sqlite3.connect(":memory:")
            self.addCleanup(history.close)
            history.execute("CREATE TABLE thread_items (thread_id, rollout_ordinal, created_at_ms, item_type, item_json)")
            history.executemany("INSERT INTO thread_items VALUES ('demo', ?, NULL, ?, ?)", [
                (1, "contextCompaction", "{}"),
                (2, "commandExecution", json.dumps({"aggregatedOutput": "x" * 10000})),
            ])
            stats, _ = mod.parse_codex_thread("demo", info, history)
            self.assertEqual(stats["compactions"], 1)
            self.assertEqual(stats["large_tool_outputs_top3"], {"commandExecution": 1})

    def test_cross_harness_index_digest_and_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            agy_dir = tdir / "agy"
            claude_dir = tdir / "claude_projects"
            codex_dir = tdir / "codex"
            repo_dir = tdir / "demo repo.v1"
            unrelated_dir = tdir / "unrelated_other_project"
            out_dir = tdir / "out"
            agy_dir.mkdir()
            claude_dir.mkdir()
            codex_dir.mkdir()
            repo_dir.mkdir()
            unrelated_dir.mkdir()

            # 1. Synthetic git repo with root README + docs + active run log
            subprocess.run(["git", "-C", str(repo_dir), "init", "-q"], check=True)
            (repo_dir / "README.md").write_text("# Demo\nLegacy OldFlagV1 still mentioned here.\n", encoding="utf-8")
            (repo_dir / "experiment-logs").mkdir()
            (repo_dir / "experiment-logs" / "RUN-01.md").write_text("# Run 01\n- Status: RUNNING\n", encoding="utf-8")

            # 2. Synthetic Antigravity DB + transcript with JSON-encoded tool args & truncated full line
            agy_cid = "12345678-1111-2222-3333-444444444444"
            agy_con = sqlite3.connect(str(agy_dir / "conversation_summaries.db"))
            agy_con.execute(
                """CREATE TABLE conversation_summaries (
                    conversation_id TEXT, title TEXT, parent_conversation_id TEXT, nesting_depth INT,
                    step_count INT, agent_name TEXT, killed INT, workspace_uris TEXT,
                    last_modified_time TEXT, status TEXT, project_id TEXT
                )"""
            )
            agy_con.execute(
                "INSERT INTO conversation_summaries VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (agy_cid, "Agy Review Session", "", 0, 7, "", 0, f'["file://{repo_dir}"]', "2026-12-10T12:00:00Z", "IDLE", "proj-demo-1"),
            )
            agy_con.commit()
            agy_con.close()

            logs_dir = agy_dir / "brain" / agy_cid / ".system_generated" / "logs"
            logs_dir.mkdir(parents=True)
            (logs_dir / "transcript.jsonl").write_text(
                "\n".join(
                    [
                        json.dumps({"step_index": 1, "type": "USER_INPUT", "created_at": "2026-12-10T11:55:00Z", "content": "<USER_REQUEST>Check plan</USER_REQUEST>"}),
                        json.dumps(
                            {
                                "step_index": 2,
                                "type": "PLANNER_RESPONSE",
                                "created_at": "2026-12-10T11:56:00Z",
                                "model": "gemini-4-carbon-high",
                                "tool_calls": [
                                    {"name": "update_focus", "args": {"focus": '"Checking options"'}},
                                    {"name": "write_file", "args": {"Path": '"/tmp/foo_clean.py"'}},
                                    {
                                        "name": "ask_question",
                                        "args": {"questions": json.dumps([{"question": "Entry granularity?", "options": ["Single", "Quick + Deep"]}])},
                                    },
                                ],
                            }
                        ),
                        json.dumps({"step_index": 3, "type": "GENERIC", "status": "DONE", "created_at": "2026-12-10T11:56:02Z", "content": "OK"}),
                        json.dumps({"step_index": 4, "type": "GENERIC", "status": "DONE", "created_at": "2026-12-10T11:56:03Z", "content": "Wrote file"}),
                        json.dumps(
                            {
                                "step_index": 5,
                                "type": "GENERIC",
                                "status": "DONE",
                                "created_at": "2026-12-10T11:57:00Z",
                                "content": "Created At: 2026-12-10T19:56:05+08:00\nCompleted At: 2026-12-10T19:57:00+08:00\nDuration: 55s\nA1: Quick + Deep",
                            }
                        ),
                        json.dumps(
                            {
                                "step_index": 6,
                                "type": "PLANNER_RESPONSE",
                                "created_at": "2026-12-10T12:00:00Z",
                                "model": "gemini-4-carbon-high",
                                "truncated_fields": ["response"],
                                "response": "Short...",
                            }
                        ),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            (logs_dir / "transcript_full.jsonl").write_text(
                "\n".join(
                    [
                        json.dumps({"step_index": 1}),
                        json.dumps({"step_index": 2}),
                        json.dumps({"step_index": 3}),
                        json.dumps({"step_index": 4}),
                        json.dumps({"step_index": 5}),
                        json.dumps({"step_index": 6, "response": "Full untruncated verdict line."}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            # 3. Synthetic Claude Code session (with space/dot slug + AskUserQuestion) + unrelated project session
            c_proj = claude_dir / re.sub(r"[^A-Za-z0-9]", "-", str(repo_dir))
            c_proj.mkdir()
            c_cid = "abcdef12-1111-2222-3333-444444444444"
            (c_proj / f"{c_cid}.jsonl").write_text(
                "\n".join(
                    [
                        json.dumps({"type": "custom-title", "customTitle": "Claude Audit Thread"}),
                        json.dumps({"type": "user", "timestamp": "2026-12-10T12:10:00Z", "cwd": str(repo_dir), "message": {"role": "user", "content": "Audit this diff"}}),
                        json.dumps(
                            {
                                "type": "assistant",
                                "timestamp": "2026-12-10T12:10:20Z",
                                "message": {
                                    "model": "claude-opus-4-6",
                                    "content": [
                                        {
                                            "type": "tool_use",
                                            "id": "toolu_ask1",
                                            "name": "AskUserQuestion",
                                            "input": {"questions": [{"question": "Trigger mode?"}]},
                                        }
                                    ],
                                },
                            }
                        ),
                        json.dumps(
                            {
                                "type": "user",
                                "timestamp": "2026-12-10T12:10:40Z",
                                "message": {
                                    "role": "user",
                                    "content": [
                                        {
                                            "type": "tool_result",
                                            "tool_use_id": "toolu_ask1",
                                            "content": 'Your questions have been answered: "Trigger mode?"="Explicit only".',
                                        }
                                    ],
                                },
                            }
                        ),
                        json.dumps(
                            {
                                "type": "assistant",
                                "timestamp": "2026-12-10T12:11:00Z",
                                "message": {
                                    "model": "claude-opus-4-6",
                                    "content": [
                                        {"type": "tool_use", "name": "Edit", "input": {"file_path": "/tmp/bar.py"}},
                                        {"type": "text", "text": "Claude final audit reply."},
                                    ],
                                },
                            }
                        ),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            c_unrel = claude_dir / re.sub(r"[^A-Za-z0-9]", "-", str(unrelated_dir))
            c_unrel.mkdir()
            (c_unrel / "deadbeef-0000-0000-0000-000000000000.jsonl").write_text(
                json.dumps({"type": "user", "timestamp": "2026-12-10T12:15:00Z", "cwd": str(unrelated_dir), "message": {"role": "user", "content": "Unrelated task"}}) + "\n",
                encoding="utf-8",
            )
            c_sub = c_proj / c_cid / "subagents"
            c_sub.mkdir(parents=True)
            (c_sub / "agent-sub1.jsonl").write_text(
                json.dumps({"type": "assistant", "timestamp": "2026-12-10T12:10:30Z", "message": {"model": "claude-haiku-4-5", "content": [{"type": "text", "text": "Subagent scan ok"}]}}) + "\n",
                encoding="utf-8",
            )

            # 4. Synthetic Codex state_5.sqlite + thread_history_1.sqlite (+ rollout_path fallback & per-step fileChange)
            x_cid = "99998888-1111-2222-3333-444444444444"
            x_unrel = "77776666-1111-2222-3333-444444444444"
            x_rollout_cid = "55554444-1111-2222-3333-444444444444"
            rollout_file = codex_dir / "rollout-fallback.jsonl"
            rollout_file.write_text(
                "\n".join(
                    [
                        json.dumps({"timestamp": "2026-12-10T12:20:00Z", "payload": {"type": "message", "role": "user", "text": "Rollout user msg"}}),
                        json.dumps({"timestamp": "2026-12-10T12:21:00Z", "payload": {"type": "message", "role": "assistant", "text": "Rollout assistant reply."}}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            s_con = sqlite3.connect(str(codex_dir / "state_5.sqlite"))
            s_con.execute(
                """CREATE TABLE threads (
                    id TEXT, title TEXT, name TEXT, cwd TEXT, created_at INT, updated_at INT,
                    model TEXT, agent_role TEXT, attached_thread_parent_id TEXT,
                    first_user_message TEXT, preview TEXT, rollout_path TEXT
                )"""
            )
            s_con.execute("CREATE TABLE thread_spawn_edges (parent_thread_id TEXT, child_thread_id TEXT, status TEXT)")
            s_con.execute(
                "INSERT INTO threads VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (x_cid, "Codex Architecture Check", "", str(repo_dir), 1765368000, 1765368600, "gpt-5.4", "", "", "Verify architecture", "Codex summary", ""),
            )
            s_con.execute(
                "INSERT INTO threads VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (x_rollout_cid, "Codex Rollout Thread", "", str(repo_dir), 1765368100, 1765368700, "gpt-5.4", "", "", "Rollout user msg", "Rollout preview", str(rollout_file)),
            )
            s_con.execute(
                "INSERT INTO threads VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (x_unrel, "Unrelated Codex Thread", "", str(unrelated_dir), 1765368000, 1765368900, "gpt-5.4", "", "", "Other work", "Other", ""),
            )
            s_con.commit()
            s_con.close()

            h_con = sqlite3.connect(str(codex_dir / "thread_history_1.sqlite"))
            h_con.execute(
                """CREATE TABLE thread_items (
                    thread_id TEXT, turn_id TEXT, item_id TEXT, rollout_ordinal INT,
                    created_at_ms INT, item_type TEXT, item_json TEXT
                )"""
            )
            h_con.execute(
                "INSERT INTO thread_items VALUES (?,?,?,?,?,?,?)",
                (x_cid, "t1", "i1", 1, 1765368000000, "userMessage", json.dumps({"content": [{"type": "text", "text": "Verify architecture"}]})),
            )
            h_con.execute(
                "INSERT INTO thread_items VALUES (?,?,?,?,?,?,?)",
                (
                    x_cid,
                    "t1",
                    "i2",
                    2,
                    1765368200000,
                    "fileChange",
                    json.dumps({"changes": [{"path": f"/tmp/z{i}.py"} for i in range(1, 8)]}),
                ),
            )
            h_con.execute(
                "INSERT INTO thread_items VALUES (?,?,?,?,?,?,?)",
                (
                    x_cid,
                    "t1",
                    "i3",
                    3,
                    1765368400000,
                    "fileChange",
                    json.dumps({"changes": [{"path": "/tmp/a_target.py"}]}),
                ),
            )
            h_con.execute(
                "INSERT INTO thread_items VALUES (?,?,?,?,?,?,?)",
                (x_cid, "t1", "i4", 4, 1765368600000, "agentMessage", json.dumps({"text": "Codex verified architecture."})),
            )
            h_con.commit()
            h_con.close()

            env = {
                **os.environ,
                "AGY_DATA_DIR": str(agy_dir),
                "CLAUDE_PROJECTS_DIR": str(claude_dir),
                "CODEX_HOME": str(codex_dir),
            }

            # Test workspace subcommand
            ws_json = out_dir / "ws.json"
            p_ws = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "workspace", "--repo", str(repo_dir), "--stale-terms", "OldFlagV1", "--out", str(ws_json)],
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            ws_data = json.loads(ws_json.read_text(encoding="utf-8"))
            self.assertEqual(len(ws_data["docs"]["stale_hits"]), 1)
            self.assertEqual(ws_data["docs"]["stale_hits"][0]["file"], "README.md")
            self.assertEqual(ws_data["pending_experiment_logs"], ["experiment-logs/RUN-01.md"])
            self.assertEqual(ws_data["cross_harness"]["claude_code_sessions"], 1)
            self.assertEqual(ws_data["cross_harness"]["codex_repo_matched_threads"], 2)
            self.assertIn("stale_hits=1", p_ws.stdout)

            # Test index subcommand across all 3 harnesses (with ANTIGRAVITY_PROJECT_ID set and space/dot workspace name)
            idx_json = out_dir / "idx.json"
            subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "index", "--project-id", "proj-demo-1", "--out", str(idx_json)],
                cwd=str(repo_dir),
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            idx_data = json.loads(idx_json.read_text(encoding="utf-8"))
            self.assertEqual({t["harness"] for t in idx_data["threads"]}, {"antigravity", "claude", "codex"})
            indexed_ids = {t["id"] for t in idx_data["threads"]}
            self.assertIn(agy_cid, indexed_ids)
            self.assertIn(c_cid, indexed_ids)
            self.assertIn(x_cid, indexed_ids)
            self.assertIn(x_rollout_cid, indexed_ids)
            self.assertNotIn("deadbeef-0000-0000-0000-000000000000", indexed_ids)
            self.assertNotIn(x_unrel, indexed_ids)

            # Test --since filtering does not inflate Claude total_top_level
            since_json = out_dir / "idx_since.json"
            subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "index", "--harness", "claude", "--workspace", "demo repo.v1", "--since", "2099-01-01", "--out", str(since_json)],
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            since_data = json.loads(since_json.read_text(encoding="utf-8"))
            self.assertEqual(since_data["total_top_level"], 0)
            self.assertFalse(since_data["truncated_by_limit"])

            # Test digest subcommand across all 3 harnesses (including ask_question, AskUserQuestion, per-step fileChange & rollout JSONL fallback)
            dig_dir = out_dir / "digests"
            subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT_PATH),
                    "digest",
                    "--threads",
                    f"{agy_cid[:8]},{c_cid[:8]},{x_cid[:8]},{x_rollout_cid[:8]}",
                    "--include-children",
                    "--out-dir",
                    str(dig_dir),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            agy_txt = (dig_dir / f"01_{agy_cid[:8]}.txt").read_text(encoding="utf-8")
            self.assertIn("write_file(foo_clean.py)", agy_txt)
            self.assertNotIn('foo_clean.py"', agy_txt)
            self.assertIn("ask_question(Entry granularity?)", agy_txt)
            self.assertIn("USER_CHOICE]", agy_txt)
            self.assertIn("A1: Quick + Deep", agy_txt)
            self.assertIn("Full untruncated verdict line.", agy_txt)

            claude_txt = (dig_dir / f"02_{c_cid[:8]}.txt").read_text(encoding="utf-8")
            self.assertIn("AskUserQuestion(Trigger mode?)", claude_txt)
            self.assertIn('USER_CHOICE]\nYour questions have been answered: "Trigger mode?"="Explicit only".', claude_txt)
            self.assertIn("Edit(bar.py)", claude_txt)
            self.assertTrue((dig_dir / f"02_{c_cid[:8]}_children").is_dir())

            codex_txt = (dig_dir / f"03_{x_cid[:8]}.txt").read_text(encoding="utf-8")
            self.assertIn("Codex verified architecture.", codex_txt)
            self.assertIn("step=3", codex_txt)
            self.assertIn("FILE_CHANGE] ['a_target.py']", codex_txt)

            rollout_txt = (dig_dir / f"04_{x_rollout_cid[:8]}.txt").read_text(encoding="utf-8")
            self.assertIn("Rollout assistant reply.", rollout_txt)

    def test_codex_compressed_rollouts_shared_id_prefixes_and_path_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            codex_dir = tdir / "codex"
            repo_dir = tdir / "demo-repo"
            other_dir = tdir / "other.proj"
            out_dir = tdir / "out"
            for d in (codex_dir, repo_dir, other_dir, tdir / "agy", tdir / "claude_projects"):
                d.mkdir()

            # Time-ordered (UUIDv7-style) IDs created close together share their first 8+ characters.
            zst_listed = "019b2c3d-4e5f-7000-8000-00000000000a"  # catalog path already ends in .zst
            zst_sibling = "019b2c3d-4e5f-7000-8000-00000000000b"  # catalog keeps the pre-compression .jsonl path
            plain = "019b2c3d-4e60-7000-8000-00000000000c"
            unrelated = "019b9999-0000-7000-8000-00000000000d"
            zst_bytes = b"\x28\xb5\x2f\xfd\n7\n"  # zstd magic, then a line that parses as a bare JSON number
            (codex_dir / "rollout-a.jsonl.zst").write_bytes(zst_bytes)
            (codex_dir / "rollout-b.jsonl.zst").write_bytes(zst_bytes)
            (codex_dir / "rollout-c.jsonl").write_text(
                "42\n"
                + json.dumps({"timestamp": "2026-12-10T12:21:00Z", "payload": {"type": "message", "role": "assistant", "text": "Plain rollout reply."}})
                + "\n",
                encoding="utf-8",
            )
            s_con = sqlite3.connect(str(codex_dir / "state_5.sqlite"))
            s_con.execute(
                """CREATE TABLE threads (
                    id TEXT, title TEXT, name TEXT, cwd TEXT, created_at INT, updated_at INT,
                    model TEXT, agent_role TEXT, attached_thread_parent_id TEXT,
                    first_user_message TEXT, preview TEXT, rollout_path TEXT
                )"""
            )
            s_con.execute("CREATE TABLE thread_spawn_edges (parent_thread_id TEXT, child_thread_id TEXT, status TEXT)")
            for tid, title, cwd, rollout in (
                (zst_listed, "Compressed A", repo_dir, codex_dir / "rollout-a.jsonl.zst"),
                (zst_sibling, "Compressed B", repo_dir, codex_dir / "rollout-b.jsonl"),
                (plain, "Plain C", repo_dir, codex_dir / "rollout-c.jsonl"),
                (unrelated, "Elsewhere", other_dir, ""),
            ):
                s_con.execute(
                    "INSERT INTO threads VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (tid, title, "", str(cwd), 1765368000, 1765368600, "gpt-5.4", "", "", "Do the work", "Preview", str(rollout)),
                )
            s_con.commit()
            s_con.close()

            env = {
                **os.environ,
                "AGY_DATA_DIR": str(tdir / "agy"),
                "CLAUDE_PROJECTS_DIR": str(tdir / "claude_projects"),
                "CODEX_HOME": str(codex_dir),
            }

            # `--workspace .` means the cwd's name; compressed rollouts are flagged, never decoded as text.
            idx_json = out_dir / "idx.json"
            p_idx = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "index", "--harness", "codex", "--workspace", ".", "--out", str(idx_json)],
                cwd=str(repo_dir),
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            idx_data = json.loads(idx_json.read_text(encoding="utf-8"))
            by_id = {t["id"]: t for t in idx_data["threads"]}
            self.assertEqual(idx_data["workspace_filter"], repo_dir.name)
            self.assertEqual(set(by_id), {zst_listed, zst_sibling, plain})
            for tid in (zst_listed, zst_sibling):
                self.assertFalse(by_id[tid]["has_transcript"])
                self.assertIn("zstd", by_id[tid]["transcript_unreadable"])
            self.assertTrue(by_id[plain]["has_transcript"])
            self.assertEqual(by_id[plain]["transcript_unreadable"], "")
            self.assertEqual(idx_data["unreadable_transcript_count"], 2)
            self.assertIn("[UNREAD]", p_idx.stdout)

            # Each printed short ID resolves to exactly one catalog thread.
            for tid, thread in by_id.items():
                self.assertEqual([i for i in (zst_listed, zst_sibling, plain, unrelated) if i.startswith(thread["short"])], [tid])
                self.assertIn(thread["short"], p_idx.stdout)

            # A prefix shared by several threads is refused with the candidates listed, not resolved to the first hit.
            dig_dir = out_dir / "digests"
            p_amb = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "digest", "--harness", "codex", "--threads", zst_listed[:8], "--out-dir", str(dig_dir)],
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(p_amb.returncode, 0)
            for tid in (zst_listed, zst_sibling, plain):
                self.assertIn(tid, p_amb.stderr)
            self.assertFalse(dig_dir.exists())

            subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT_PATH),
                    "digest",
                    "--harness",
                    "codex",
                    "--threads",
                    f"{by_id[zst_sibling]['short']},{by_id[plain]['short']}",
                    "--out-dir",
                    str(dig_dir),
                ],
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("TRANSCRIPT NOT READ", (dig_dir / f"01_{zst_sibling[:8]}.txt").read_text(encoding="utf-8"))
            self.assertIn("Plain rollout reply.", (dig_dir / f"02_{plain[:8]}.txt").read_text(encoding="utf-8"))

    def test_workspace_reads_renamed_notes_folder_once(self) -> None:
        def snapshot(repo: Path) -> dict:
            out = repo.parent / f"{repo.name}.json"
            subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "workspace", "--repo", str(repo), "--out", str(out)],
                env={**os.environ, "HOME": str(repo.parent)},
                capture_output=True,
                text=True,
                check=True,
            )
            return json.loads(out.read_text(encoding="utf-8"))

        with tempfile.TemporaryDirectory() as tmp:
            for layout, folder in (("mainline", "project"), ("records", "notes"), ("linked", "project"), ("unrelated", "project")):
                repo = Path(tmp).resolve() / layout
                notes = repo / "docs" / folder
                (notes / "experiments").mkdir(parents=True)
                (notes / "experiments" / "run-1.md").write_text("# Run 1\n\nStatus: RUNNING\n", encoding="utf-8")
                (repo / "docs" / "guide.md").write_text("# Guide\n", encoding="utf-8")
                if layout == "mainline":
                    (notes / "MAINLINE.md").write_text("# Mainline\n", encoding="utf-8")
                elif layout != "unrelated":
                    (notes / "plans").mkdir()
                    (notes / "README.md").write_text("# Index\n", encoding="utf-8")
                if layout == "linked":
                    (repo / "docs" / "earlier-name").symlink_to(folder)
                result = snapshot(repo)
                self.assertEqual(result["pending_experiment_logs"], [f"docs/{folder}/experiments/run-1.md"], layout)
                # Without a mainline file or an index beside record folders, the folder may be anything: read all of docs.
                expected = ("docs", 2) if layout == "unrelated" else (f"docs/{folder}", 2)
                self.assertEqual((result["docs"]["root"], result["docs"]["count"]), expected, layout)


if __name__ == "__main__":
    unittest.main()

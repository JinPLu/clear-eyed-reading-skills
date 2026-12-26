#!/usr/bin/env python3
"""Read-only project & session forensic CLI for Clear-Eyed Review (zero external dependencies).

Supports three local agent harnesses plus pure-git fallback:
  - Antigravity (~/.gemini/antigravity/conversation_summaries.db + brain/<id> transcripts/swarms)
  - Claude Code (~/.claude/projects/<slug>/<id>.jsonl + <id>/subagents/agent-*.jsonl)
  - OpenAI Codex (~/.codex/state_*.sqlite + thread_history_*.sqlite + rollout JSONL fallback)

Subcommands:
  index      List project sessions across enabled harnesses (including cross-workspace threads
             matching --query) with step bounds, cross-thread references, subagent counts, and
             conditional git/compute/swarm signals.
  digest     Extract step-anchored session digests with untruncated full-line recovery, cross-thread
             reference resolution (--follow-refs), and child-subagent forensics (--include-children,
             --min-step / --max-step).
  workspace  Snapshot git HEAD/commits/dirty tree, root + docs stale-term hits, unclosed run logs,
             and local session availability across Antigravity, Claude Code, and Codex.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from typing import Any, Iterable


def detect_local_tz():
    return datetime.now().astimezone().tzinfo or timezone.utc


LOCAL_TZ = detect_local_tz()
AGY_ROOT = Path(os.environ.get("AGY_DATA_DIR", os.path.expanduser("~/.gemini/antigravity")))
CLAUDE_PROJECTS = Path(os.environ.get("CLAUDE_PROJECTS_DIR", os.path.expanduser("~/.claude/projects")))
CODEX_ROOT = Path(os.environ.get("CODEX_HOME", os.path.expanduser("~/.codex")))
ZSTD_MAGIC = b"\x28\xb5\x2f\xfd"

UUID_RE = re.compile(r"\b([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\b")
CONV_TITLE_REF_RE = re.compile(r'@\[conversation:"([^"]+)"\]')
CONV_URI_REF_RE = re.compile(r"conversation://([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})")
PLACEHOLDER_TITLES = {"...", "…", "<title>", "title", "conversation", "..."}
GIT_COMMIT_CMD_RE = re.compile(r"(?:^|&&|\|\||;)\s*git(?:\s+-C\s+\S+|\s+--[\w=-]+)*\s+commit\b", re.M)
GIT_PUSH_CMD_RE = re.compile(r"(?:^|&&|\|\||;)\s*git(?:\s+-C\s+\S+|\s+--[\w=-]+)*\s+push\b", re.M)


def count_git_mutations(cmd: str) -> tuple[int, int]:
    head = cmd.split("<<", 1)[0] if "<<" in cmd else cmd
    return (1 if GIT_COMMIT_CMD_RE.search(head) else 0, 1 if GIT_PUSH_CMD_RE.search(head) else 0)

LOG_ACTIVE_STATUS_RE = re.compile(
    r"(?:^|\n)\s*[-*]?\s*\**(?:状态|Status)\**\s*[:：][^\n]{0,160}\b"
    r"(?:SUBMITTED(?:_QUEUEING)?|QUEUEING|RUNNING|IN_PROGRESS|PENDING)\b"
    r"|(?:^|\n)##+\s+[^\n]*(?:待运行完成|运行中|进行中)",
    re.I,
)
CORRECTION_HINTS = (
    "不对", "脱节", "打补丁", "合理吗", "没到位", "浪费", "止损", "叫停", "复查",
    "大忌", "不要", "为什么", "乱", "埋雷", "错了", "停掉", "暂停", "丢信息",
    "wrong", "drift", "stop", "revert", "broken", "why did you", "unverified",
)
ROOT_DOC_GLOBS = ("README.md", "README_*.md", "AGENTS.md", "CLAUDE.md", "GEMINI.md", "PLAN.md", "TODO.md")


def unpack_arg(val: Any) -> Any:
    """Decode JSON-serialized string values stored inside Antigravity tool_calls[].args."""
    if not isinstance(val, str):
        return val
    s = val.strip()
    if len(s) >= 2 and ((s[0] == '"' and s[-1] == '"') or (s[0] in "{[" and s[-1] in "}]")):
        try:
            return json.loads(s)
        except Exception:
            if s[0] == '"' and s[-1] == '"':
                return s[1:-1]
    return val


def unpack_str(val: Any) -> str:
    v = unpack_arg(val)
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return str(v)


def parse_dt(ts: str | int | float | None) -> datetime | None:
    if ts is None or ts == "":
        return None
    try:
        if isinstance(ts, (int, float)) or (isinstance(ts, str) and ts.isdigit()):
            num = float(ts)
            if num > 1e11:
                num /= 1000.0
            if num <= 0:
                return None
            return datetime.fromtimestamp(num, tz=timezone.utc)
        s = str(ts).strip()
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def fmt_ts(ts: str | int | float | None) -> str:
    dt = parse_dt(ts)
    if dt is None:
        return str(ts)[:16] if ts else ""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(LOCAL_TZ).strftime("%m-%d %H:%M")


def to_iso_utc(ts: str | int | float | None) -> str:
    dt = parse_dt(ts)
    if dt is None:
        return str(ts or "")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_user_text(content: Any) -> str:
    if not content:
        return ""
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict):
                if item.get("type") in ("text", "input_text") or ("text" in item and item.get("type") != "tool_result"):
                    parts.append(str(item.get("text", "")))
            elif isinstance(item, str):
                parts.append(item)
        text = "\n".join(p for p in parts if p)
    else:
        text = str(content)
    m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", text, re.S)
    return (m.group(1) if m else text).strip()


def extract_conv_mentions(text: str, title_to_id: dict[str, str], self_id: str = "") -> list[str]:
    refs: list[str] = []
    if not text:
        return refs
    cleaned = text.replace('\\"', '"')
    for uid in CONV_URI_REF_RE.findall(cleaned):
        if uid != self_id and uid not in refs:
            refs.append(uid)
    for raw_title in CONV_TITLE_REF_RE.findall(cleaned):
        t = raw_title.strip()
        if not t or t.lower() in PLACEHOLDER_TITLES or set(t) <= {".", "…", "*"}:
            continue
        uid = title_to_id.get(t.lower(), "")
        ref = uid or f"title:{t}"
        if ref != self_id and ref not in refs:
            refs.append(ref)
    return refs


def unique_short_ids(ids: Iterable[str], floor: int = 8) -> dict[str, str]:
    """Map each ID to its shortest prefix (at least `floor` chars) that no other ID in the catalog shares.

    Time-ordered IDs (UUIDv7) from one harness often share their first 8 characters, so a fixed
    8-char short ID cannot be passed back to `digest` unambiguously.
    """
    ordered = sorted(set(ids))
    shorts: dict[str, str] = {}
    for i, cur in enumerate(ordered):
        need = floor
        for j in (i - 1, i + 1):
            if 0 <= j < len(ordered):
                need = max(need, len(os.path.commonprefix([cur, ordered[j]])) + 1)
        shorts[cur] = cur[:need]
    return shorts


def match_thread_ids(tok: str, ids: Iterable[str]) -> list[str]:
    """An exact ID wins; otherwise every ID that starts with the token."""
    pool = list(ids)
    return [tok] if tok in pool else [i for i in pool if i.startswith(tok)]


def open_ro_sqlite(db_path: Path) -> sqlite3.Connection | None:
    if not db_path.is_file():
        return None
    try:
        return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    except sqlite3.Error:
        return None


def latest_codex_db(prefix: str) -> Path | None:
    if not CODEX_ROOT.is_dir():
        return None
    candidates = sorted(
        CODEX_ROOT.glob(f"{prefix}_*.sqlite"),
        key=lambda p: (
            int(re.search(r"_(\d+)\.sqlite$", p.name).group(1))
            if re.search(r"_(\d+)\.sqlite$", p.name)
            else 0
        ),
    )
    return candidates[-1] if candidates else None


# ---------------------------------------------------------------------------
# Antigravity adapter
# ---------------------------------------------------------------------------


def parse_system_message(content: str | None) -> dict[str, Any]:
    raw = (content or "").strip()
    m_inner = re.search(r"<SYSTEM_MESSAGE>\s*(.*?)\s*</SYSTEM_MESSAGE>", raw, re.S)
    body = m_inner.group(1).strip() if m_inner else raw
    m_sender = re.search(r"sender=([^\s]+)", body)
    sender = m_sender.group(1) if m_sender else ""
    m_content = re.search(r"content=(.*)", body, re.S)
    payload = m_content.group(1).strip() if m_content else body

    wf_children: list[str] = []
    if 'Workflow "' in payload or "run_workflow" in payload or "[agent:" in payload:
        for m in re.finditer(r":\s*(?:done|failed|error)\s*\(([0-9a-f-]{36})\)", payload):
            wf_children.append(m.group(1))
        kind = "WORKFLOW_RESULT"
    elif "/task-" in sender:
        kind = "TASK_OR_TIMER"
    elif UUID_RE.fullmatch(sender):
        kind = "SUBAGENT_REPLY"
    elif "BROWSER_HOST_FACTS" in raw:
        kind = "BROWSER_HOST_FACTS"
    else:
        kind = "SYSTEM_NOTE"

    return {
        "kind": kind,
        "sender": sender,
        "workflow_children": wf_children,
        "preview": payload.replace("\n", " ")[:420],
    }


def load_agy_catalog(con: sqlite3.Connection | None) -> tuple[dict[str, dict], dict[str, list[dict]], dict[str, str]]:
    meta_map: dict[str, dict] = {}
    children_map: dict[str, list[dict]] = {}
    title_to_id: dict[str, str] = {}
    parent_override: dict[str, str] = {}

    if con is not None:
        try:
            for cid, pid in con.execute("SELECT conversation_id, parent_id FROM conversation_parents"):
                if cid and pid:
                    parent_override[cid] = pid
        except sqlite3.OperationalError:
            pass
        rows = con.execute(
            """SELECT conversation_id, title, parent_conversation_id, nesting_depth,
                      step_count, agent_name, killed, workspace_uris, last_modified_time, status
               FROM conversation_summaries ORDER BY last_modified_time DESC"""
        ).fetchall()
        for cid, title, parent, depth, steps, agent, killed, ws_uris, lmt, status in rows:
            eff_parent = parent or parent_override.get(cid, "")
            clean_title = (title or agent or "(untitled)").strip()
            info = {
                "id": cid,
                "short": cid[:8],
                "harness": "antigravity",
                "title": clean_title,
                "parent": eff_parent,
                "steps": steps or 0,
                "agent_name": agent or "",
                "killed": bool(killed),
                "depth": depth or 0,
                "workspace_uris": ws_uris or "",
                "last_modified_utc": lmt or "",
                "status": status or "",
            }
            meta_map[cid] = info
            if (depth or 0) == 0 and not (agent or "").strip() and title:
                title_to_id.setdefault(title.strip().lower(), cid)
            if (depth or 0) > 0 or eff_parent:
                children_map.setdefault(eff_parent, []).append(info)

    brain_dir = AGY_ROOT / "brain"
    if brain_dir.is_dir():
        for name in os.listdir(brain_dir):
            if (brain_dir / name).is_dir():
                meta_map.setdefault(
                    name,
                    {
                        "id": name,
                        "short": name[:8],
                        "harness": "antigravity",
                        "title": "(unknown)",
                        "parent": "",
                        "steps": 0,
                        "agent_name": "",
                        "killed": False,
                        "depth": 0,
                        "workspace_uris": "",
                        "last_modified_utc": "",
                        "status": "",
                    },
                )
    for cid, short in unique_short_ids(meta_map).items():
        meta_map[cid]["short"] = short
    return meta_map, children_map, title_to_id


def scan_swarm_members(bdir: Path) -> dict[str, Any]:
    mpath = bdir / ".system_generated" / "swarm" / "members.json"
    if not mpath.is_file():
        return {"total": 0, "unkilled": []}
    try:
        data = json.loads(mpath.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {"total": 0, "unkilled": []}
    members = data if isinstance(data, list) else (data.get("members") or list(data.values()))
    unkilled, total = [], 0
    for item in members:
        if not isinstance(item, dict):
            continue
        total += 1
        if not item.get("killed", False) and str(item.get("state", "")).lower() != "killed":
            unkilled.append(item.get("name") or item.get("id") or "unknown")
    return {"total": total, "unkilled": unkilled}


def read_swarm_board_summary(bdir: Path, max_lines: int = 30) -> list[str]:
    bpath = bdir / ".system_generated" / "swarm" / "board.jsonl"
    if not bpath.is_file():
        return []
    lines = []
    with bpath.open("r", encoding="utf-8", errors="replace") as f:
        for idx, raw in enumerate(f, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                ev = json.loads(raw)
            except Exception:
                continue
            sender = ev.get("agent") or ev.get("sender") or ev.get("author") or ev.get("from") or "?"
            body = str(ev.get("text") or ev.get("body") or ev.get("message") or ev.get("content") or "").replace("\n", " ")
            raw_ts = ev.get("time") or ev.get("created_at") or ev.get("timestamp") or ""
            ts = raw_ts[5:16] if isinstance(raw_ts, str) and len(raw_ts) >= 16 and raw_ts[4] == "-" and "T" not in raw_ts else fmt_ts(raw_ts)
            lines.append(f"  board#{idx} [{ts} {sender}]: {body[:260]}")
    if len(lines) > max_lines:
        keep = max_lines // 2
        lines = lines[:keep] + [f"  ... ({len(lines) - 2 * keep} middle board messages omitted) ..."] + lines[-keep:]
    return lines


class FullTranscriptReader:
    """Lazy line-indexed reader for transcript_full.jsonl so truncated turns unpack cleanly."""

    def __init__(self, tpath: Path) -> None:
        self.fpath = tpath.with_name("transcript_full.jsonl")
        self._offsets: list[int] | None = None

    def get_line(self, line_no: int) -> dict[str, Any] | None:
        if not self.fpath.is_file() or line_no < 1:
            return None
        try:
            if self._offsets is None:
                self._offsets = [0]
                with self.fpath.open("rb") as bf:
                    while bf.readline():
                        self._offsets.append(bf.tell())
            if line_no >= len(self._offsets):
                return None
            with self.fpath.open("rb") as bf:
                bf.seek(self._offsets[line_no - 1])
                raw = bf.readline().decode("utf-8", errors="replace")
            return json.loads(raw)
        except Exception:
            return None


def read_path(args: Any) -> str:
    args = unpack_arg(args)
    if not isinstance(args, dict):
        return ""
    return unpack_str(args.get("file_path") or args.get("Path") or args.get("path") or args.get("AbsolutePath"))


def tool_text_length(content: Any) -> int:
    """Count returned characters, excluding JSON framing and non-text blocks."""
    if isinstance(content, str):
        return len(content)
    if isinstance(content, list):
        return sum(tool_text_length(block) for block in content)
    if isinstance(content, dict):
        return tool_text_length(content.get("text") or content.get("content"))
    return 0


class SessionTraffic:
    """Session-wide counters. A call and its result share an ID but can replay separately."""

    def __init__(self) -> None:
        self.compactions = self.duration_ms = self.max_tokens = self.tool_calls = 0
        self.names: dict[str, str] = {}
        self.results: set[str] = set()
        self.reads: Counter[str] = Counter()
        self.large: Counter[str] = Counter()

    def compact(self, event: dict) -> None:
        self.compactions += 1
        meta = event.get("compactMetadata") or event
        if isinstance(meta, dict):
            ms = meta.get("durationMs", meta.get("duration_ms"))
            tokens = meta.get("preTokens", meta.get("pre_tokens"))
            if isinstance(ms, int) and ms > 0:
                self.duration_ms += ms
            if isinstance(tokens, int):
                self.max_tokens = max(self.max_tokens, tokens)

    def call(self, name: str, args: Any, uid: str = "") -> bool:
        if uid:
            if uid in self.names:
                return False
            self.names[uid] = name
        self.tool_calls += 1
        if name in ("Read", "read_file"):
            path = read_path(args)
            if path:
                self.reads[os.path.normpath(path)] += 1
        return True

    def result(self, content: Any, uid: str = "", name: str = "") -> bool:
        if uid:
            if uid in self.results:
                return False
            self.results.add(uid)
            name = self.names.get(uid, name)
        if tool_text_length(content) >= 10_000:
            self.large[name or "unknown"] += 1
        return True

    def stats(self) -> dict[str, Any]:
        top = [(p, n) for p, n in self.reads.most_common(3) if n >= 2]
        # Keep full paths only when basenames would collide in the displayed top three.
        basenames = Counter(os.path.basename(p) for p, _ in top)
        return {
            "tool_calls": self.tool_calls,
            "compactions": self.compactions,
            "compact_duration_ms": self.duration_ms,
            "max_pre_compact_tokens": self.max_tokens,
            "large_tool_outputs": sum(self.large.values()),
            "large_tool_outputs_top3": dict(self.large.most_common(3)),
            "repeated_reads": sum(n >= 2 for n in self.reads.values()),
            "repeated_reads_top3": {
                (p if basenames[os.path.basename(p)] > 1 else os.path.basename(p)): n for p, n in top
            },
        }


def traffic_summary(stats: dict, detail: bool = False) -> str:
    signals = []
    if detail and stats["tool_calls"]:
        signals.append(f"tool_calls={stats['tool_calls']}")
    if stats["compactions"]:
        signals.append(f"compactions={stats['compactions']}")
    if stats["compact_duration_ms"]:
        signals.append(f"compact_time={stats['compact_duration_ms'] / 1000:g}s")
    if detail and stats["max_pre_compact_tokens"]:
        signals.append(f"max_pre_compact_tokens={stats['max_pre_compact_tokens']}")
    for key, label in (("large_tool_outputs", "large_outputs>=10k"), ("repeated_reads", "repeated_reads")):
        if stats[key]:
            signals.append(f"{label}={stats[key]}")
            if detail:
                signals.append(str(stats[key + "_top3"]))
    return " ".join(signals)


def traffic_header(stats: dict, summary: dict | None) -> list[str]:
    if summary is not None:
        summary.update(stats)
    line = traffic_summary(stats, detail=True)
    return [f"Session traffic: {line}"] if line else []


def empty_stats() -> dict[str, Any]:
    return {
        **SessionTraffic().stats(),
        "has_transcript": False,
        "transcript_unreadable": "",
        "tsize_kb": 0,
        "start_local": "",
        "end_local": "",
        "max_step_index": -1,
        "user_turn_count": 0,
        "first_user": "",
        "last_assistant": "",
        "models": {},
        "error_steps": 0,
        "sys_err_count": 0,
        "gpu": {"apply": 0, "release": 0, "queue": 0},
        "git": {"commit": 0, "push": 0},
        "swarm_calls": 0,
        "subagent_calls": 0,
        "subagent_polls": 0,
        "workflow_calls": 0,
        "workflow_children": [],
        "referenced_threads": [],
        "correction_count": 0,
        "files_edited": [],
    }


def clean_agy_tool_output(raw: str) -> str:
    lines = []
    for ln in (raw or "").splitlines():
        if ln.startswith(("Created At: ", "Completed At: ", "Duration: ")):
            continue
        lines.append(ln)
    return "\n".join(lines).strip()


def format_ask_questions_brief(raw_questions: Any) -> str:
    qs = unpack_arg(raw_questions)
    if isinstance(qs, str):
        try:
            qs = json.loads(qs)
        except Exception:
            return qs[:120]
    if isinstance(qs, list):
        titles = [str(q.get("question") or "").strip() for q in qs if isinstance(q, dict) and q.get("question")]
        if titles:
            return "; ".join(titles)[:160]
    return str(qs or "")[:120]


def track_agy_event(ev: dict, line_no: int, reader: FullTranscriptReader, pending: list[str], traffic: SessionTraffic) -> str:
    """Recover truncated tool data and pair GENERIC results in planner order for both views."""
    kind = ev.get("type")
    trunc = ev.get("truncated_fields") or []
    if kind == "CHECKPOINT":
        traffic.compact(ev)
    elif kind == "USER_INPUT":
        pending.clear()
    elif kind == "PLANNER_RESPONSE":
        if "tool_calls" in trunc:
            full = reader.get_line(line_no)
            if full and full.get("tool_calls"):
                ev["tool_calls"] = full["tool_calls"]
        pending.clear()
        for tc in ev.get("tool_calls") or []:
            name = str(tc.get("name") or "")
            pending.append(name)
            traffic.call(name, tc.get("args") or {})
    elif kind == "GENERIC" and pending:
        name = pending.pop(0)
        if "content" in trunc:
            full = reader.get_line(line_no)
            if full and full.get("content"):
                ev["content"] = full["content"]
        traffic.result(ev.get("content"), name=name)
        return name
    return ""


def scan_agy_transcript_stats(tpath: Path, title_to_id: dict[str, str] | None = None, self_id: str = "") -> dict[str, Any]:
    if not tpath.is_file():
        return empty_stats()
    t2id = title_to_id or {}
    full_reader = FullTranscriptReader(tpath)
    traffic = SessionTraffic()
    models: dict[str, int] = {}
    files_edited: set[str] = set()
    wf_children: list[str] = []
    ref_threads: list[str] = []
    pending_tool_names: list[str] = []
    first_ts = last_ts = first_user = last_assistant = ""
    max_step = -1
    user_cnt = err_cnt = sys_err = gpu_a = gpu_r = gpu_q = g_cmt = g_push = 0
    swm = sub = sub_poll = wf_calls = cor = 0

    with tpath.open("r", encoding="utf-8", errors="replace") as f:
        for line_no, raw in enumerate(f, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                ev = json.loads(raw)
            except Exception:
                continue
            si = ev.get("step_index")
            if isinstance(si, int) and si > max_step:
                max_step = si
            ts = ev.get("created_at") or ev.get("timestamp") or ""
            if ts:
                if not first_ts:
                    first_ts = ts
                last_ts = ts
            etype, status = ev.get("type", ""), ev.get("status", "")
            trunc = ev.get("truncated_fields") or []
            popped_tool = track_agy_event(ev, line_no, full_reader, pending_tool_names, traffic)
            if status == "ERROR":
                err_cnt += 1
            if etype == "ERROR_MESSAGE":
                sys_err += 1
            elif etype == "USER_INPUT":
                raw_content = ev.get("content") or ev.get("user_response") or ""
                if trunc:
                    fev = full_reader.get_line(line_no)
                    if fev:
                        raw_content = fev.get("content") or fev.get("user_response") or raw_content
                txt = parse_user_text(raw_content)
                user_cnt += 1
                if not first_user:
                    first_user = txt[:180].replace("\n", " ")
                if any(k in txt.lower() for k in CORRECTION_HINTS):
                    cor += 1
                for r in extract_conv_mentions(str(raw_content), t2id, self_id):
                    if r not in ref_threads:
                        ref_threads.append(r)
            elif etype == "GENERIC" and popped_tool == "ask_question":
                ans = clean_agy_tool_output(str(ev.get("content") or ""))
                if ans:
                    user_cnt += 1
                    if any(k in ans.lower() for k in CORRECTION_HINTS):
                        cor += 1
            elif etype == "SYSTEM_MESSAGE":
                content_str = ev.get("content", "")
                if "content" in trunc:
                    fev = full_reader.get_line(line_no)
                    if fev and fev.get("content"):
                        content_str = fev["content"]
                info = parse_system_message(content_str)
                for wid in info["workflow_children"]:
                    if wid not in wf_children:
                        wf_children.append(wid)
            elif etype == "PLANNER_RESPONSE":
                m = ev.get("model")
                if m:
                    models[m] = models.get(m, 0) + 1
                tcs = ev.get("tool_calls") or []
                resp = str(ev.get("response") or ev.get("content") or "")
                if ("response" in trunc or "content" in trunc) and (
                    "conversation://" in resp or "@[conversation:" in resp or not tcs
                ):
                    fev = full_reader.get_line(line_no)
                    if fev:
                        resp = str(fev.get("response") or fev.get("content") or resp)
                for r in extract_conv_mentions(resp, t2id, self_id):
                    if r not in ref_threads:
                        ref_threads.append(r)
                if resp and not tcs:
                    last_assistant = resp.replace("\n", " ")[:240]
                for tc in tcs:
                    name, a = tc.get("name", ""), tc.get("args") or {}
                    if name == "call_mcp_tool":
                        tn = unpack_str(a.get("ToolName"))
                        if "gpu_apply" in tn:
                            gpu_a += 1
                        elif "gpu_release" in tn:
                            gpu_r += 1
                        elif "gpu_queue" in tn:
                            gpu_q += 1
                    elif name == "run_command":
                        cmd = unpack_str(a.get("CommandLine"))
                        c_inc, p_inc = count_git_mutations(cmd)
                        g_cmt += c_inc
                        g_push += p_inc
                    elif name in ("edit_file", "write_file"):
                        p = unpack_str(a.get("Path"))
                        if p:
                            files_edited.add(p)
                    elif name == "swarm":
                        swm += 1
                    elif name == "invoke_subagent":
                        sub += 1
                    elif name == "manage_subagents" and unpack_str(a.get("Action")) == "list":
                        sub_poll += 1
                    elif name == "run_workflow":
                        wf_calls += 1
                    elif name == "finish" and a:
                        decoded_a = {k: unpack_arg(v) for k, v in a.items()}
                        last_assistant = json.dumps(decoded_a, ensure_ascii=False)[:240]

    return {
        **traffic.stats(),
        "has_transcript": True,
        "tsize_kb": tpath.stat().st_size // 1024,
        "start_local": fmt_ts(first_ts),
        "end_local": fmt_ts(last_ts),
        "max_step_index": max_step,
        "user_turn_count": user_cnt,
        "first_user": first_user,
        "last_assistant": last_assistant,
        "models": models,
        "error_steps": err_cnt,
        "sys_err_count": sys_err,
        "gpu": {"apply": gpu_a, "release": gpu_r, "queue": gpu_q},
        "git": {"commit": g_cmt, "push": g_push},
        "swarm_calls": swm,
        "subagent_calls": sub,
        "subagent_polls": sub_poll,
        "workflow_calls": wf_calls,
        "workflow_children": wf_children,
        "referenced_threads": ref_threads,
        "correction_count": cor,
        "files_edited": sorted(files_edited),
    }


def index_agy_threads(
    ws: str,
    proj: str,
    since: str,
    search_terms: list[str],
    no_cross_workspace: bool,
    include_workflow_agents: bool,
    limit: int,
) -> tuple[list[dict[str, Any]], int, int, int]:
    con = open_ro_sqlite(AGY_ROOT / "conversation_summaries.db")
    if con is None:
        return [], 0, 0, 0
    meta_map, children_map, title_to_id = load_agy_catalog(con)
    conds, params = [], []
    if proj and ws:
        conds.append("(project_id = ? OR workspace_uris LIKE ?)")
        params.extend([proj, f"%{ws}%"])
    elif proj:
        conds.append("project_id = ?")
        params.append(proj)
    elif ws:
        conds.append("workspace_uris LIKE ?")
        params.append(f"%{ws}%")
    if since:
        conds.append("last_modified_time >= ?")
        params.append(since)
    where = "WHERE " + " AND ".join(conds) if conds else ""
    rows = con.execute(
        f"""SELECT conversation_id, title, step_count, last_modified_time, status,
                   project_id, parent_conversation_id, nesting_depth, agent_name, killed, workspace_uris
            FROM conversation_summaries {where} ORDER BY last_modified_time DESC""",
        params,
    ).fetchall()

    primary_ids = {r[0] for r in rows}
    cross_ws_ids: set[str] = set()
    if not no_cross_workspace and search_terms:
        for term in search_terms:
            like = f"%{term}%"
            try:
                xrows = con.execute(
                    """SELECT DISTINCT cs.conversation_id, cs.title, cs.step_count, cs.last_modified_time, cs.status,
                              cs.project_id, cs.parent_conversation_id, cs.nesting_depth, cs.agent_name, cs.killed, cs.workspace_uris
                       FROM conversation_summaries cs
                       LEFT JOIN conversations_fts fts ON cs.conversation_id = fts.conversation_id
                       WHERE cs.nesting_depth = 0 AND (cs.agent_name IS NULL OR cs.agent_name = '')
                         AND (cs.title LIKE ? OR fts.user_body LIKE ?)
                       ORDER BY cs.last_modified_time DESC""",
                    (like, like),
                ).fetchall()
            except sqlite3.OperationalError:
                xrows = con.execute(
                    """SELECT DISTINCT conversation_id, title, step_count, last_modified_time, status,
                              project_id, parent_conversation_id, nesting_depth, agent_name, killed, workspace_uris
                       FROM conversation_summaries
                       WHERE nesting_depth = 0 AND (agent_name IS NULL OR agent_name = '')
                         AND title LIKE ?
                       ORDER BY last_modified_time DESC""",
                    (like,),
                ).fetchall()
            for xr in xrows:
                if xr[0] not in primary_ids and (not since or (xr[3] or "") >= since):
                    rows.append(xr)
                    primary_ids.add(xr[0])
                    cross_ws_ids.add(xr[0])

    rows.sort(key=lambda r: r[3] or "", reverse=True)
    top = [r for r in rows if (r[7] or 0) == 0 and (include_workflow_agents or not (r[8] or "").strip())]
    wf_cnt = sum(1 for r in rows if (r[7] or 0) == 0 and (r[8] or "").strip())
    total_sub_all = sum(len(children_map.get(r[0], [])) for r in top)

    items = []
    for r in top[:limit]:
        cid, title, db_steps, lmt, status = r[0], r[1] or "(untitled)", r[2], r[3], r[4]
        bdir = AGY_ROOT / "brain" / cid
        stats = scan_agy_transcript_stats(bdir / ".system_generated" / "logs" / "transcript.jsonl", title_to_id, cid)
        swm = scan_swarm_members(bdir)
        ch = children_map.get(cid, [])
        total_sub = len(ch) + len(stats["workflow_children"])
        arts = sorted(fn for fn in os.listdir(bdir) if fn.endswith((".md", ".html")) and not fn.startswith(".")) if bdir.is_dir() else []
        items.append(
            {
                "id": cid,
                "short": meta_map[cid]["short"] if cid in meta_map else cid,
                "harness": "antigravity",
                "title": title,
                "db_steps": db_steps,
                "cross_workspace": cid in cross_ws_ids,
                "workspace_uris": r[10] or "",
                "last_modified_utc": to_iso_utc(lmt),
                "status": status or "",
                "artifacts": arts,
                "children_count": len(ch),
                "workflow_children_count": len(stats["workflow_children"]),
                "total_subagents": total_sub,
                "children": [
                    {
                        "id": c["id"],
                        "short": c["short"],
                        "role": c["title"],
                        "steps": c["steps"],
                        "status": c["status"],
                        "killed": c["killed"],
                    }
                    for c in ch
                ],
                "swarm_members": swm,
                "files_edited_count": len(stats["files_edited"]),
                **{k: v for k, v in stats.items() if k != "files_edited"},
            }
        )
    return items, len(top), total_sub_all, wf_cnt


def format_agy_digest(
    cid: str,
    title: str,
    meta_map: dict[str, dict],
    children_map: dict[str, list[dict]],
    title_to_id: dict[str, str],
    min_step: int | None,
    max_step: int | None,
    max_user_chars: int,
    max_reply_chars: int,
    summary: dict | None = None,
) -> tuple[str, list[str], list[str]]:
    bdir = AGY_ROOT / "brain" / cid
    tpath = bdir / ".system_generated" / "logs" / "transcript.jsonl"
    full_reader = FullTranscriptReader(tpath)
    traffic = SessionTraffic()
    events, models, files_edited = [], {}, set()
    subagent_spawns: list[str] = []
    wf_children: list[str] = []
    ref_threads: list[str] = []
    pending_tool_names: list[str] = []
    gpu = {"apply": 0, "release": 0, "queue": 0}
    git = {"commit": 0, "push": 0}
    err_cnt = sys_err = user_cnt = sub_polls = 0
    first_ts = last_ts = ""
    max_seen = -1

    if tpath.is_file():
        with tpath.open("r", encoding="utf-8", errors="replace") as f:
            for line_no, raw in enumerate(f, 1):
                raw = raw.strip()
                if not raw:
                    continue
                try:
                    ev = json.loads(raw)
                except Exception:
                    continue
                si = ev.get("step_index")
                if isinstance(si, int) and si > max_seen:
                    max_seen = si
                ts = ev.get("created_at") or ev.get("timestamp") or ""
                if ts:
                    if not first_ts:
                        first_ts = ts
                    last_ts = ts

                etype, status = ev.get("type", ""), ev.get("status", "")
                trunc = ev.get("truncated_fields") or []
                popped_tool = track_agy_event(ev, line_no, full_reader, pending_tool_names, traffic)

                if etype == "SYSTEM_MESSAGE":
                    content_str = ev.get("content", "")
                    if "content" in trunc:
                        fev = full_reader.get_line(line_no)
                        if fev and fev.get("content"):
                            content_str = fev["content"]
                    sinfo = parse_system_message(content_str)
                    for wid in sinfo["workflow_children"]:
                        if wid not in wf_children:
                            wf_children.append(wid)
                else:
                    sinfo = None

                if min_step is not None and isinstance(si, int) and si < min_step:
                    continue
                if max_step is not None and isinstance(si, int) and si > max_step:
                    continue

                ts_loc = fmt_ts(ts)
                ttag = f" [full_jsonl_line={line_no} truncated={','.join(trunc)}]" if trunc else ""

                if status == "ERROR":
                    err_cnt += 1
                if etype == "ERROR_MESSAGE":
                    sys_err += 1
                    events.append(f"[step={si} {ts_loc} SYS_ERROR]{ttag} {str(ev.get('content') or '')[:260].replace(chr(10), ' ')}")
                elif etype == "USER_INPUT":
                    user_cnt += 1
                    raw_u = ev.get("content") or ev.get("user_response") or ""
                    if trunc:
                        fev = full_reader.get_line(line_no)
                        if fev:
                            raw_u = fev.get("content") or fev.get("user_response") or raw_u
                    for r in extract_conv_mentions(str(raw_u), title_to_id, cid):
                        if r not in ref_threads:
                            ref_threads.append(r)
                    events.append(f"[step={si} {ts_loc} USER]{ttag}\n{parse_user_text(raw_u)[:max_user_chars]}")
                elif etype == "SYSTEM_MESSAGE" and sinfo is not None:
                    events.append(f"[step={si} {ts_loc} {sinfo['kind']} sender={sinfo['sender'][:36]}]{ttag}\n  {sinfo['preview']}")
                elif etype == "PLANNER_RESPONSE":
                    m = ev.get("model")
                    if m:
                        models[m] = models.get(m, 0) + 1
                    tcs = ev.get("tool_calls") or []
                    resp = str(ev.get("response") or ev.get("content") or "")
                    if ("response" in trunc or "content" in trunc) and not tcs:
                        fev = full_reader.get_line(line_no)
                        if fev:
                            resp = str(fev.get("response") or fev.get("content") or resp)
                    for r in extract_conv_mentions(resp, title_to_id, cid):
                        if r not in ref_threads:
                            ref_threads.append(r)
                    briefs = []
                    for tc in tcs:
                        name, a = tc.get("name", ""), tc.get("args") or {}
                        if name == "call_mcp_tool":
                            tn = unpack_str(a.get("ToolName"))
                            srv = unpack_str(a.get("ServerName"))
                            arg_s = unpack_str(a.get("Arguments"))[:80]
                            if "gpu_apply" in tn:
                                gpu["apply"] += 1
                            elif "gpu_release" in tn:
                                gpu["release"] += 1
                            elif "gpu_queue" in tn:
                                gpu["queue"] += 1
                            briefs.append(f"mcp:{srv}/{tn}({arg_s})")
                        elif name == "run_command":
                            cmd = unpack_str(a.get("CommandLine"))
                            summ = unpack_str(a.get("toolSummary")) or cmd
                            c_inc, p_inc = count_git_mutations(cmd)
                            git["commit"] += c_inc
                            git["push"] += p_inc
                            briefs.append(f"cmd({summ[:65]})")
                        elif name in ("edit_file", "write_file"):
                            p = unpack_str(a.get("Path"))
                            if p:
                                files_edited.add(p)
                            briefs.append(f"{name}({os.path.basename(p)})")
                        elif name == "ask_question":
                            briefs.append(f"ask_question({format_ask_questions_brief(a.get('questions'))})")
                        elif name == "invoke_subagent":
                            tname = unpack_str(a.get("TypeName"))
                            mdl = unpack_str(a.get("Model")) or "inherit"
                            role = unpack_str(a.get("Role"))
                            spec = f"{tname}/{mdl}:{role}"
                            subagent_spawns.append(f"step={si} {spec}")
                            briefs.append(f"invoke_subagent({spec})")
                        elif name == "send_message":
                            rec = unpack_str(a.get("Recipient"))[:12]
                            msg = unpack_str(a.get("Message"))[:55]
                            briefs.append(f"send_message(to={rec} msg={msg})")
                        elif name == "manage_subagents":
                            act = unpack_str(a.get("Action"))
                            if act == "list":
                                sub_polls += 1
                            briefs.append(f"manage_subagents({act})")
                        elif name in ("run_workflow", "swarm", "schedule"):
                            desc = unpack_str(a.get("Description"))
                            sw_act = unpack_str(a.get("action"))
                            sw_nm = unpack_str(a.get("name"))
                            dur = unpack_str(a.get("DurationSeconds"))
                            detail = desc or (f"{sw_act}:{sw_nm}" if sw_act else f"dur={dur}")
                            briefs.append(f"{name}({detail[:55]})")
                    if resp and not tcs:
                        events.append(f"[step={si} {ts_loc} ASSISTANT_FINAL]{ttag}\n{resp[:max_reply_chars]}")
                    elif resp and (len(resp) > 120 or any(tc.get("name") == "ask_question" for tc in tcs)):
                        events.append(f"[step={si} {ts_loc} ASSISTANT_MID tools={'; '.join(briefs[:5])}]{ttag}\n{resp[:1400]}")
                    elif briefs:
                        events.append(f"[step={si} {ts_loc} TOOLS]{ttag} " + "; ".join(briefs[:10]))
                elif etype == "GENERIC":
                    if popped_tool == "ask_question":
                        ans = clean_agy_tool_output(str(ev.get("content") or ""))
                        if ans:
                            user_cnt += 1
                            events.append(f"[step={si} {ts_loc} USER_CHOICE]{ttag}\n{ans[:max_user_chars]}")
                    if status == "ERROR":
                        events.append(f"[step={si} {ts_loc} TOOL_ERROR]{ttag} {str(ev.get('content', ''))[:320].replace(chr(10), ' ')}")

    arts = sorted(fn for fn in os.listdir(bdir) if fn.endswith((".md", ".html")) and not fn.startswith(".")) if bdir.is_dir() else []
    swm = scan_swarm_members(bdir)
    board = read_swarm_board_summary(bdir)
    direct_children = children_map.get(cid, [])
    all_child_ids: list[str] = [c["id"] for c in direct_children] + [
        w for w in wf_children if w not in {c["id"] for c in direct_children}
    ]
    ref_labels = [f"{r[:8]} ({meta_map[r]['title']})" if r in meta_map else r for r in ref_threads]

    parts = [
        f"# Thread {cid[:8]} ({cid}) [antigravity]",
        f"Title: {title} | Workspace: {meta_map.get(cid, {}).get('workspace_uris', '')}",
        f"Transcript: {tpath} (max_step_index={max_seen}; slice min={min_step} max={max_step})",
        f"Time(Local): {fmt_ts(first_ts)} -> {fmt_ts(last_ts)} | UserTurns(in slice): {user_cnt} | ToolErr: {err_cnt} | SysErr: {sys_err} | SubagentPolls: {sub_polls}",
        f"Models: {models} | Git: commit={git['commit']} push={git['push']} | GPU: {gpu}",
        *traffic_header(traffic.stats(), summary),
        f"CrossThreadRefs({len(ref_labels)}): {ref_labels}",
        f"Artifacts: {arts}",
        f"FilesEdited({len(files_edited)}): {sorted(files_edited)[:35]}",
        "Anchor note: cite `step=N` below (true transcript step_index), not this digest file's line number.",
        "",
        "\n\n".join(events),
    ]

    if all_child_ids or subagent_spawns or swm["total"] or board:
        parts.append("\n## Subagent, Workflow & Swarm Forensics")
        if subagent_spawns:
            parts.append(f"Parent invoke_subagent calls ({len(subagent_spawns)}, list_polls={sub_polls}): {', '.join(subagent_spawns[:15])}")
        if all_child_ids:
            parts.append(f"Linked child agents ({len(all_child_ids)}: {len(direct_children)} subagent + {len(wf_children)} workflow):")
            for child_id in all_child_ids[:25]:
                cmeta = meta_map.get(child_id, {})
                ctpath = AGY_ROOT / "brain" / child_id / ".system_generated" / "logs" / "transcript.jsonl"
                cst = scan_agy_transcript_stats(ctpath, title_to_id, child_id)
                kind_tag = "workflow" if child_id in wf_children else "subagent"
                m_short = ",".join(f"{k.replace('gemini-4-', '')}:{v}" for k, v in sorted(cst["models"].items(), key=lambda x: -x[1])[:2])
                edits_n = len(cst["files_edited"])
                edits_sample = f" edited={[os.path.basename(p) for p in cst['files_edited'][:4]]}" if edits_n else ""
                gpu_tag = f" gpu={cst['gpu']}" if sum(cst["gpu"].values()) else ""
                git_tag = f" git={cst['git']}" if sum(cst["git"].values()) else ""
                parts.append(
                    f"  - {child_id[:8]} [{kind_tag} role={cmeta.get('title', '?')} killed={cmeta.get('killed', False)}] "
                    f"max_step={cst['max_step_index']} models=[{m_short}] err={cst['error_steps']}/{cst['sys_err_count']}"
                    f"{edits_sample}{git_tag}{gpu_tag}"
                )
                if cst["last_assistant"]:
                    parts.append(f"      final: {cst['last_assistant'][:200]}")
        if swm["total"]:
            parts.append(f"Swarm members: total={swm['total']} unkilled={swm['unkilled']}")
        if board:
            parts.append("Swarm board highlights:")
            parts.extend(board)

    resolved_refs = [r for r in ref_threads if r in meta_map]
    return "\n".join(parts) + "\n", all_child_ids, resolved_refs


# ---------------------------------------------------------------------------
# Claude Code adapter (~/.claude/projects/<encoded-cwd>/<session>.jsonl)
# ---------------------------------------------------------------------------


def list_claude_session_files() -> list[Path]:
    if not CLAUDE_PROJECTS.is_dir():
        return []
    out: list[Path] = []
    for proj_dir in CLAUDE_PROJECTS.iterdir():
        if not proj_dir.is_dir():
            continue
        for jf in proj_dir.glob("*.jsonl"):
            if jf.is_file():
                out.append(jf)
    return sorted(out, key=lambda p: p.stat().st_mtime, reverse=True)


def fresh_claude_blocks(role: str, blocks: list, traffic: SessionTraffic, seen_text: set[tuple[str, str, str]]) -> list:
    """Filter preservedSegment replays before counting errors, choices or tool side effects."""
    fresh = []
    first_id = ""
    for b in blocks:
        kind = b.get("type") if isinstance(b, dict) else None
        if role == "assistant" and kind == "tool_use":
            args = b.get("input") if isinstance(b.get("input"), dict) else {}
            uid = str(b.get("id") or "")
            first_id = first_id or uid
            if not traffic.call(str(b.get("name") or ""), args, uid):
                continue
        elif role == "user" and kind == "tool_result":
            uid = str(b.get("tool_use_id") or "")
            first_id = first_id or uid
            if not traffic.result(b.get("content"), uid):
                continue
        fresh.append(b)
    if not first_id:
        return fresh
    # Replayed narration must not become a final reply. Keep new text alongside old IDs.
    kept = []
    replay = len(fresh) < len(blocks)
    for b in fresh:
        text = b.get("text") if isinstance(b, dict) else b
        if isinstance(text, str) and text:
            key = (role, first_id, text)
            if replay and key in seen_text:
                continue
            seen_text.add(key)
        elif replay and isinstance(b, dict) and b.get("type") not in ("tool_use", "tool_result"):
            continue
        kept.append(b)
    return kept


def parse_claude_jsonl(
    jpath: Path,
    min_step: int | None = None,
    max_step: int | None = None,
    max_user_chars: int = 3500,
    max_reply_chars: int = 5000,
    build_events: bool = False,
) -> tuple[dict[str, Any], list[str]]:
    stats = empty_stats()
    if not jpath.is_file():
        return stats, []
    models: dict[str, int] = {}
    files_edited: set[str] = set()
    traffic = SessionTraffic()
    seen_text: set[tuple[str, str, str]] = set()
    events: list[str] = []
    first_ts = last_ts = first_user = last_assistant = custom_title = cwd = ""
    step = user_cnt = err_cnt = sub = g_cmt = g_push = gpu_a = gpu_r = gpu_q = cor = 0

    title_json = jpath.with_suffix("") / "custom-title.json"
    if title_json.is_file():
        try:
            tdata = json.loads(title_json.read_text(encoding="utf-8", errors="replace"))
            custom_title = str(tdata.get("customTitle") or tdata.get("title") or "").strip()
        except Exception:
            pass

    with jpath.open("r", encoding="utf-8", errors="replace") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            try:
                ev = json.loads(raw)
            except Exception:
                continue
            etype = ev.get("type", "")
            if etype == "system" and ev.get("subtype") == "compact_boundary":
                traffic.compact(ev)
                continue
            if etype == "custom-title" and ev.get("customTitle"):
                custom_title = str(ev["customTitle"]).strip()
                continue
            if etype not in ("user", "assistant"):
                continue
            # Anchor steps to the original message ordinals, even when a replay is skipped.
            step += 1
            msg = ev.get("message") if isinstance(ev.get("message"), dict) else {}
            content = msg.get("content")
            if isinstance(content, list) and content:
                content = fresh_claude_blocks(etype, content, traffic, seen_text)
                if not content:
                    continue
            ts = ev.get("timestamp") or ""
            if ts:
                if not first_ts:
                    first_ts = ts
                last_ts = ts
            if not cwd and ev.get("cwd"):
                cwd = str(ev["cwd"])

            in_slice = (min_step is None or step >= min_step) and (max_step is None or step <= max_step)

            if etype == "user":
                if isinstance(content, list):
                    tool_errs = [b for b in content if isinstance(b, dict) and b.get("type") == "tool_result" and b.get("is_error")]
                    if tool_errs:
                        err_cnt += len(tool_errs)
                        if build_events and in_slice:
                            preview = str(tool_errs[0].get("content", ""))[:260].replace("\n", " ")
                            events.append(f"[step={step} {fmt_ts(ts)} TOOL_ERROR] {preview}")
                    for b in content:
                        if not isinstance(b, dict) or b.get("type") != "tool_result":
                            continue
                        tuid = str(b.get("tool_use_id") or "")
                        answer = b.get("content") or ""
                        if traffic.names.get(tuid) == "AskUserQuestion" or (
                            isinstance(answer, str) and answer.lstrip().startswith("Your questions have been answered:")
                        ):
                            btxt = str(answer).strip()
                            user_cnt += 1
                            if any(k in btxt.lower() for k in CORRECTION_HINTS):
                                cor += 1
                            if build_events and in_slice and btxt:
                                events.append(f"[step={step} {fmt_ts(ts)} USER_CHOICE]\n{btxt[:max_user_chars]}")
                txt = parse_user_text(content)
                if txt:
                    user_cnt += 1
                    if not first_user:
                        first_user = txt[:180].replace("\n", " ")
                    if any(k in txt.lower() for k in CORRECTION_HINTS):
                        cor += 1
                    if build_events and in_slice:
                        events.append(f"[step={step} {fmt_ts(ts)} USER]\n{txt[:max_user_chars]}")
            elif etype == "assistant":
                m = msg.get("model") or ev.get("requestedModel")
                if m:
                    models[str(m)] = models.get(str(m), 0) + 1
                texts: list[str] = []
                briefs: list[str] = []
                if isinstance(content, list):
                    for b in content:
                        if not isinstance(b, dict):
                            continue
                        bt = b.get("type")
                        if bt == "text" and b.get("text"):
                            texts.append(str(b["text"]))
                        elif bt == "tool_use":
                            tname = str(b.get("name") or "")
                            inp = b.get("input") if isinstance(b.get("input"), dict) else {}
                            if tname in ("Read", "read_file"):
                                fp = read_path(inp)
                                briefs.append(f"{tname}({os.path.basename(fp)})" if fp else tname)
                            elif tname in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
                                fp = str(inp.get("file_path") or inp.get("notebook_path") or "")
                                if fp:
                                    files_edited.add(fp)
                                briefs.append(f"{tname}({os.path.basename(fp)})")
                            elif tname == "Bash":
                                cmd = str(inp.get("command") or "")
                                desc = str(inp.get("description") or cmd)
                                c_inc, p_inc = count_git_mutations(cmd)
                                g_cmt += c_inc
                                g_push += p_inc
                                briefs.append(f"Bash({desc[:65]})")
                            elif tname in ("Agent", "Task"):
                                sub += 1
                                desc = str(inp.get("description") or inp.get("subagent_type") or "")
                                briefs.append(f"{tname}({desc[:55]})")
                            elif tname == "AskUserQuestion":
                                briefs.append(f"AskUserQuestion({format_ask_questions_brief(inp.get('questions'))})")
                            else:
                                if "gpu_apply" in tname:
                                    gpu_a += 1
                                elif "gpu_release" in tname:
                                    gpu_r += 1
                                elif "gpu_queue" in tname:
                                    gpu_q += 1
                                briefs.append(f"{tname}")
                elif isinstance(content, str) and content:
                    texts.append(content)
                joined = "\n".join(t.strip() for t in texts if t.strip())
                if joined:
                    last_assistant = joined.replace("\n", " ")[:240]
                if build_events and in_slice:
                    if joined and not briefs:
                        events.append(f"[step={step} {fmt_ts(ts)} ASSISTANT_FINAL]\n{joined[:max_reply_chars]}")
                    elif joined:
                        events.append(f"[step={step} {fmt_ts(ts)} ASSISTANT_MID tools={'; '.join(briefs[:6])}]\n{joined[:1400]}")
                    elif briefs:
                        events.append(f"[step={step} {fmt_ts(ts)} TOOLS] " + "; ".join(briefs[:10]))

    sub_dir = jpath.with_suffix("") / "subagents"
    sub_files = sorted(sub_dir.glob("*.jsonl")) if sub_dir.is_dir() else []

    stats.update(
        {
            **traffic.stats(),
            "has_transcript": True,
            "tsize_kb": jpath.stat().st_size // 1024,
            "start_local": fmt_ts(first_ts),
            "end_local": fmt_ts(last_ts),
            "last_modified_utc": to_iso_utc(last_ts or jpath.stat().st_mtime),
            "max_step_index": step,
            "user_turn_count": user_cnt,
            "first_user": first_user,
            "last_assistant": last_assistant,
            "title": custom_title or (first_user[:72] if first_user else jpath.stem),
            "cwd": cwd or jpath.parent.name,
            "models": models,
            "error_steps": err_cnt,
            "gpu": {"apply": gpu_a, "release": gpu_r, "queue": gpu_q},
            "git": {"commit": g_cmt, "push": g_push},
            "subagent_calls": max(sub, len(sub_files)),
            "correction_count": cor,
            "files_edited": sorted(files_edited),
            "subagent_files": [str(sf) for sf in sub_files],
        }
    )
    return stats, events


def index_claude_threads(
    ws: str,
    since: str,
    search_terms: list[str],
    no_cross_workspace: bool,
    limit: int,
) -> tuple[list[dict[str, Any]], int, int]:
    files = list_claude_session_files()
    if not files:
        return [], 0, 0
    ws_norm = re.sub(r"[^a-z0-9]+", "-", ws.lower()).strip("-") if ws else ""
    shorts = unique_short_ids(jf.stem for jf in files)
    matched: list[tuple[Path, bool]] = []
    for jf in files:
        p_norm = re.sub(r"[^a-z0-9]+", "-", jf.parent.name.lower()).strip("-")
        is_primary = (not ws_norm) or (ws_norm in p_norm)
        if is_primary:
            matched.append((jf, False))
        elif not no_cross_workspace and search_terms:
            try:
                head = jf.open("rb").read(32768).decode("utf-8", errors="replace").lower()
                if any(t.lower() in head for t in search_terms):
                    matched.append((jf, True))
            except Exception:
                continue

    items: list[dict[str, Any]] = []
    total_top = 0
    total_sub = 0
    for jf, is_xws in matched:
        st, _ = parse_claude_jsonl(jf, build_events=False)
        lmt = st.get("last_modified_utc", "")
        if since and lmt and lmt < since:
            continue
        total_top += 1
        sub_cnt = len(st.get("subagent_files", []))
        total_sub += sub_cnt
        if len(items) >= limit:
            continue
        cid = jf.stem
        items.append(
            {
                "id": cid,
                "short": shorts[cid],
                "harness": "claude",
                "title": st["title"],
                "db_steps": st["max_step_index"],
                "cross_workspace": is_xws,
                "workspace_uris": st["cwd"],
                "last_modified_utc": lmt,
                "status": "",
                "artifacts": [],
                "children_count": sub_cnt,
                "workflow_children_count": 0,
                "total_subagents": max(sub_cnt, st["subagent_calls"]),
                "children": [
                    {"id": Path(sf).stem, "short": Path(sf).stem[:14], "role": "subagent", "steps": 0, "status": "", "killed": False}
                    for sf in st.get("subagent_files", [])
                ],
                "swarm_members": {"total": 0, "unkilled": []},
                "files_edited_count": len(st["files_edited"]),
                **{k: v for k, v in st.items() if k not in ("files_edited", "subagent_files", "title", "cwd", "last_modified_utc")},
            }
        )
    return items, total_top, total_sub


def format_claude_digest(
    jpath: Path,
    min_step: int | None,
    max_step: int | None,
    max_user_chars: int,
    max_reply_chars: int,
    summary: dict | None = None,
) -> tuple[str, list[Path]]:
    st, events = parse_claude_jsonl(jpath, min_step, max_step, max_user_chars, max_reply_chars, build_events=True)
    cid = jpath.stem
    sub_files = [Path(p) for p in st.get("subagent_files", [])]
    parts = [
        f"# Thread {cid[:8]} ({cid}) [claude]",
        f"Title: {st['title']} | Workspace: {st['cwd']}",
        f"Transcript: {jpath} (max_step_index={st['max_step_index']}; slice min={min_step} max={max_step})",
        f"Time(Local): {st['start_local']} -> {st['end_local']} | UserTurns: {st['user_turn_count']} | ToolErr: {st['error_steps']}",
        f"Models: {st['models']} | Git: commit={st['git']['commit']} push={st['git']['push']} | GPU: {st['gpu']}",
        *traffic_header(st, summary),
        f"FilesEdited({len(st['files_edited'])}): {st['files_edited'][:35]}",
        "Anchor note: cite `step=N` below (1-based message ordinal in session JSONL).",
        "",
        "\n\n".join(events),
    ]
    if sub_files:
        parts.append(f"\n## Subagent Forensics ({len(sub_files)} child JSONLs)")
        for sf in sub_files[:25]:
            cst, _ = parse_claude_jsonl(sf, build_events=False)
            edits_sample = f" edited={[os.path.basename(p) for p in cst['files_edited'][:4]]}" if cst["files_edited"] else ""
            parts.append(
                f"  - {sf.stem} max_step={cst['max_step_index']} models={cst['models']} err={cst['error_steps']}{edits_sample}"
            )
            if cst["last_assistant"]:
                parts.append(f"      final: {cst['last_assistant'][:200]}")
    return "\n".join(parts) + "\n", sub_files


CODEX_COMPACTIONS = ("compacted", "context_compacted", "contextCompaction", "contextCompacted")


def load_codex_rollout_rows(rpath_str: str) -> tuple[list[tuple[int, int | None, str, str]], str]:
    """Return (rows, unreadable_reason) for a Codex rollout JSONL.

    Codex zstd-compresses finished rollouts to `<name>.jsonl.zst` while the catalog can keep the
    old `.jsonl` path. This stdlib-only tool cannot decompress them, so it reports them as
    unreadable instead of decoding compressed bytes as text or returning an empty transcript.
    """
    if not rpath_str:
        return [], ""
    rpath = Path(rpath_str).expanduser()
    if not rpath.is_file():
        rpath = rpath.with_name(rpath.name + ".zst")
        if not rpath.is_file():
            return [], ""
    with rpath.open("rb") as fb:
        if fb.read(4) == ZSTD_MAGIC:
            return [], f"zstd-compressed rollout not read: {rpath}"
    rows: list[tuple[int, int | None, str, str]] = []
    with rpath.open("r", encoding="utf-8", errors="replace") as f:
        for ord_no, raw in enumerate(f, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                ev = json.loads(raw)
            except Exception:
                continue
            if not isinstance(ev, dict):
                continue
            payload = ev.get("payload") if isinstance(ev.get("payload"), dict) else ev
            itype = str(payload.get("type") or ev.get("type") or "")
            if ev.get("type") in CODEX_COMPACTIONS:
                itype = ev["type"]
            elif itype in ("message", "user", "assistant"):
                role = str(payload.get("role") or itype)
                itype = "userMessage" if role == "user" else "agentMessage"
            dt = parse_dt(ev.get("timestamp") or payload.get("timestamp"))
            ts_ms = int(dt.timestamp() * 1000) if dt else None
            rows.append((ord_no, ts_ms, itype, json.dumps(payload, ensure_ascii=False)))
    return rows, ""


def parse_codex_thread(
    tid: str,
    tmeta: dict[str, Any],
    h_con: sqlite3.Connection | None,
    min_step: int | None = None,
    max_step: int | None = None,
    max_user_chars: int = 3500,
    max_reply_chars: int = 5000,
    build_events: bool = False,
) -> tuple[dict[str, Any], list[str]]:
    stats = empty_stats()
    traffic = SessionTraffic()
    files_edited: set[str] = set()
    events: list[str] = []
    models: dict[str, int] = {tmeta["model"]: 1} if tmeta.get("model") else {}
    first_ts = tmeta.get("created_at")
    last_ts = tmeta.get("updated_at")
    first_user = str(tmeta.get("first_user_message") or "")[:180].replace("\n", " ")
    last_assistant = str(tmeta.get("preview") or "")[:240].replace("\n", " ")
    max_ord = -1
    user_cnt = err_cnt = sub = g_cmt = g_push = gpu_a = gpu_r = gpu_q = cor = 0
    rows: list[tuple[int, int | None, str, str]] = []
    unreadable = ""

    if h_con is not None:
        try:
            rows = h_con.execute(
                """SELECT rollout_ordinal, created_at_ms, item_type, item_json
                   FROM thread_items WHERE thread_id = ? ORDER BY rollout_ordinal ASC""",
                (tid,),
            ).fetchall()
        except sqlite3.OperationalError:
            rows = []
    if not rows and tmeta.get("rollout_path"):
        rows, unreadable = load_codex_rollout_rows(str(tmeta["rollout_path"]))

    for ord_no, ts_ms, itype, raw_json in rows:
        if isinstance(ord_no, int) and ord_no > max_ord:
            max_ord = ord_no
        if ts_ms:
            if not first_ts:
                first_ts = ts_ms
            last_ts = ts_ms
        in_slice = (min_step is None or ord_no >= min_step) and (max_step is None or ord_no <= max_step)
        try:
            d = json.loads(raw_json)
        except Exception:
            continue

        if itype in CODEX_COMPACTIONS:
            traffic.compact(d)
        elif itype in ("function_call", "custom_tool_call", "tool_use"):
            uid = str(d.get("call_id") or d.get("id") or "")
            traffic.call(str(d.get("name") or ""), d.get("arguments") or d.get("input"), uid)
        elif itype in ("function_call_output", "custom_tool_call_output", "tool_result"):
            uid = str(d.get("call_id") or d.get("tool_use_id") or "")
            traffic.result(d.get("output") or d.get("content"), uid)
        elif itype == "userMessage":
            txt = parse_user_text(d.get("content") or d.get("text") or "")
            if txt:
                user_cnt += 1
                if not first_user:
                    first_user = txt[:180].replace("\n", " ")
                if any(k in txt.lower() for k in CORRECTION_HINTS):
                    cor += 1
                if build_events and in_slice:
                    events.append(f"[step={ord_no} {fmt_ts(ts_ms)} USER]\n{txt[:max_user_chars]}")
        elif itype == "agentMessage":
            txt = str(d.get("text") or "").strip()
            if not txt and d.get("questions"):
                txt = format_ask_questions_brief(d.get("questions"))
            if txt:
                last_assistant = txt.replace("\n", " ")[:240]
                if build_events and in_slice:
                    events.append(f"[step={ord_no} {fmt_ts(ts_ms)} ASSISTANT]\n{txt[:max_reply_chars]}")
        elif itype == "commandExecution":
            traffic.call(itype, {})
            traffic.result(d.get("aggregatedOutput"), name=itype)
            cmd = str(d.get("command") or "")
            status = str(d.get("status") or "")
            c_inc, p_inc = count_git_mutations(cmd)
            g_cmt += c_inc
            g_push += p_inc
            if status.lower() in ("failed", "error"):
                err_cnt += 1
            if build_events and in_slice:
                events.append(f"[step={ord_no} {fmt_ts(ts_ms)} CMD status={status}] {cmd[:140]}")
        elif itype == "fileChange":
            traffic.call(itype, {})
            step_files: list[str] = []
            for ch in d.get("changes") or []:
                fp = str(ch.get("path") or ch.get("file") or "") if isinstance(ch, dict) else str(ch)
                if fp:
                    files_edited.add(fp)
                    step_files.append(fp)
            if build_events and in_slice:
                changed = [os.path.basename(p) for p in step_files[:8]]
                events.append(f"[step={ord_no} {fmt_ts(ts_ms)} FILE_CHANGE] {changed}")
        elif itype == "collabAgentToolCall":
            traffic.call(itype, {})
            sub += 1
            if build_events and in_slice:
                events.append(
                    f"[step={ord_no} {fmt_ts(ts_ms)} SUBAGENT tool={d.get('tool', '')} model={d.get('model', '')}] "
                    f"receivers={d.get('receiverThreadIds', [])} prompt={str(d.get('prompt') or '')[:140]}"
                )
        elif itype == "mcpToolCall":
            name = str(d.get("tool") or itype)
            traffic.call(name, d.get("arguments"))
            traffic.result(d.get("result"), name=name)
            t_str = json.dumps(d, ensure_ascii=False)
            if "gpu_apply" in t_str:
                gpu_a += 1
            elif "gpu_release" in t_str:
                gpu_r += 1
            elif "gpu_queue" in t_str:
                gpu_q += 1
            if build_events and in_slice:
                events.append(f"[step={ord_no} {fmt_ts(ts_ms)} MCP] {t_str[:160]}")

    stats.update(
        {
            **traffic.stats(),
            "has_transcript": bool(rows),
            "transcript_unreadable": unreadable,
            "tsize_kb": sum(len(r[3]) for r in rows) // 1024 if rows else 0,
            "start_local": fmt_ts(first_ts),
            "end_local": fmt_ts(last_ts),
            "max_step_index": max_ord if rows else 0,
            "user_turn_count": user_cnt or (1 if first_user else 0),
            "first_user": first_user,
            "last_assistant": last_assistant,
            "models": models,
            "error_steps": err_cnt,
            "gpu": {"apply": gpu_a, "release": gpu_r, "queue": gpu_q},
            "git": {"commit": g_cmt, "push": g_push},
            "subagent_calls": sub,
            "correction_count": cor,
            "files_edited": sorted(files_edited),
        }
    )
    return stats, events


def load_codex_catalog() -> tuple[sqlite3.Connection | None, sqlite3.Connection | None, dict[str, dict], dict[str, list[str]]]:
    s_db = latest_codex_db("state")
    h_db = latest_codex_db("thread_history")
    s_con = open_ro_sqlite(s_db) if s_db else None
    h_con = open_ro_sqlite(h_db) if h_db else None
    tmap: dict[str, dict] = {}
    children_edges: dict[str, list[str]] = {}
    child_set: set[str] = set()
    if s_con is None:
        return None, h_con, tmap, children_edges
    try:
        for pid, cid in s_con.execute("SELECT parent_thread_id, child_thread_id FROM thread_spawn_edges"):
            if pid and cid:
                children_edges.setdefault(pid, []).append(cid)
                child_set.add(cid)
    except sqlite3.OperationalError:
        pass
    try:
        cols = {r[1] for r in s_con.execute("PRAGMA table_info(threads)").fetchall()}
        rp_expr = "rollout_path" if "rollout_path" in cols else "''"
        rows = s_con.execute(
            f"""SELECT id, title, name, cwd, created_at, updated_at, model, agent_role,
                       attached_thread_parent_id, first_user_message, preview, {rp_expr}
                FROM threads ORDER BY updated_at DESC"""
        ).fetchall()
        for tid, title, name, cwd, cat, uat, mdl, role, att_parent, first_u, prev, rpath in rows:
            eff_parent = att_parent or ""
            if eff_parent:
                children_edges.setdefault(eff_parent, []).append(tid)
                child_set.add(tid)
            clean_title = (title or name or (str(first_u or "").strip()[:72]) or "(untitled)").replace("\n", " ").strip()
            tmap[tid] = {
                "id": tid,
                "title": clean_title,
                "cwd": cwd or "",
                "created_at": cat,
                "updated_at": uat,
                "model": mdl or "",
                "agent_role": role or "",
                "is_child": bool(tid in child_set or (role or "").strip() or eff_parent),
                "first_user_message": first_u or "",
                "preview": prev or "",
                "rollout_path": rpath or "",
            }
    except sqlite3.OperationalError:
        pass
    return s_con, h_con, tmap, children_edges


def index_codex_threads(
    ws: str,
    since: str,
    search_terms: list[str],
    no_cross_workspace: bool,
    limit: int,
) -> tuple[list[dict[str, Any]], int, int]:
    s_con, h_con, tmap, children_edges = load_codex_catalog()
    if s_con is None or not tmap:
        return [], 0, 0
    ws_low = ws.lower() if ws else ""
    shorts = unique_short_ids(tmap)
    matched: list[tuple[dict[str, Any], bool]] = []
    for tid, info in tmap.items():
        if info["is_child"]:
            continue
        lmt = to_iso_utc(info["updated_at"])
        if since and lmt and lmt < since:
            continue
        is_primary = (not ws_low) or (ws_low in info["cwd"].lower())
        if is_primary:
            matched.append((info, False))
        elif not no_cross_workspace and search_terms:
            hay = f"{info['title']} {info['first_user_message']}".lower()
            if any(t.lower() in hay for t in search_terms):
                matched.append((info, True))

    total_sub = sum(len(children_edges.get(m[0]["id"], [])) for m in matched)
    items: list[dict[str, Any]] = []
    for info, is_xws in matched[:limit]:
        tid = info["id"]
        st, _ = parse_codex_thread(tid, info, h_con, build_events=False)
        cids = children_edges.get(tid, [])
        items.append(
            {
                "id": tid,
                "short": shorts[tid],
                "harness": "codex",
                "title": info["title"],
                "db_steps": st["max_step_index"],
                "cross_workspace": is_xws,
                "workspace_uris": info["cwd"],
                "last_modified_utc": to_iso_utc(info["updated_at"]),
                "status": "",
                "artifacts": [],
                "children_count": len(cids),
                "workflow_children_count": 0,
                "total_subagents": max(len(cids), st["subagent_calls"]),
                "children": [
                    {
                        "id": c,
                        "short": shorts.get(c, c),
                        "role": tmap.get(c, {}).get("agent_role") or "subagent",
                        "steps": 0,
                        "status": "",
                        "killed": False,
                    }
                    for c in cids
                ],
                "swarm_members": {"total": 0, "unkilled": []},
                "files_edited_count": len(st["files_edited"]),
                **{k: v for k, v in st.items() if k != "files_edited"},
            }
        )
    return items, len(matched), total_sub


def format_codex_digest(
    tid: str,
    tmap: dict[str, dict],
    children_edges: dict[str, list[str]],
    h_con: sqlite3.Connection | None,
    min_step: int | None,
    max_step: int | None,
    max_user_chars: int,
    max_reply_chars: int,
    summary: dict | None = None,
) -> tuple[str, list[str]]:
    info = tmap[tid]
    st, events = parse_codex_thread(tid, info, h_con, min_step, max_step, max_user_chars, max_reply_chars, build_events=True)
    cids = children_edges.get(tid, [])
    parts = [
        f"# Thread {tid[:8]} ({tid}) [codex]",
        f"Title: {info['title']} | Workspace: {info['cwd']}",
        f"Store: ~/.codex (max_step_index={st['max_step_index']}; slice min={min_step} max={max_step})",
        f"Time(Local): {st['start_local']} -> {st['end_local']} | UserTurns: {st['user_turn_count']} | CmdErr: {st['error_steps']}",
        f"Models: {st['models']} | Git: commit={st['git']['commit']} push={st['git']['push']} | GPU: {st['gpu']}",
        *traffic_header(st, summary),
        f"FilesEdited({len(st['files_edited'])}): {st['files_edited'][:35]}",
        "Anchor note: cite `step=N` below (Codex rollout_ordinal).",
        "",
        "\n\n".join(events),
    ]
    if st["transcript_unreadable"]:
        parts.insert(3, f"TRANSCRIPT NOT READ ({st['transcript_unreadable']}); the fields below are catalog metadata only.")
    if cids:
        parts.append(f"\n## Subagent Forensics ({len(cids)} child threads)")
        for c in cids[:25]:
            cinfo = tmap.get(c, {"id": c, "title": c[:8], "cwd": "", "model": ""})
            cst, _ = parse_codex_thread(c, cinfo, h_con, build_events=False)
            edits_sample = f" edited={[os.path.basename(p) for p in cst['files_edited'][:4]]}" if cst["files_edited"] else ""
            parts.append(
                f"  - {c[:8]} [role={cinfo.get('agent_role') or 'subagent'}] max_step={cst['max_step_index']} "
                f"models={cst['models']} err={cst['error_steps']}{edits_sample}"
                f"{' [UNREAD: zstd-compressed transcript]' if cst['transcript_unreadable'] else ''}"
            )
            if cst["last_assistant"]:
                parts.append(f"      final: {cst['last_assistant'][:200]}")
    return "\n".join(parts) + "\n", cids


# ---------------------------------------------------------------------------
# Cross-harness commands: index, digest, workspace
# ---------------------------------------------------------------------------


def encode_claude_slugs(path: Path) -> set[str]:
    raw = str(path)
    return {
        re.sub(r"[^A-Za-z0-9]", "-", raw),
        "-" + raw.lstrip("/").replace("/", "-"),
    }


def detect_cross_harness_sessions(repo: Path, raw_repo: Path | None = None) -> dict[str, Any]:
    info: dict[str, Any] = {}
    agy_db = AGY_ROOT / "conversation_summaries.db"
    if agy_db.is_file():
        info["antigravity_db"] = str(agy_db)
    if CLAUDE_PROJECTS.is_dir():
        candidate_slugs = set(encode_claude_slugs(repo))
        if raw_repo is not None:
            candidate_slugs.update(encode_claude_slugs(raw_repo.expanduser()))
        cfiles = []
        for slug in candidate_slugs:
            cdir = CLAUDE_PROJECTS / slug
            if cdir.is_dir():
                cfiles.extend(cdir.glob("*.jsonl"))
        if cfiles:
            uniq = sorted({p.resolve(): p for p in cfiles}.values(), key=lambda p: p.stat().st_mtime, reverse=True)
            info["claude_code_sessions"] = len(uniq)
            info["claude_code_latest"] = [p.stem for p in uniq[:5]]
    s_db = latest_codex_db("state")
    if s_db and s_db.is_file():
        con = open_ro_sqlite(s_db)
        if con is not None:
            try:
                cnt = con.execute("SELECT count(*) FROM threads WHERE cwd LIKE ?", (f"%{repo.name}%",)).fetchone()[0]
                total = con.execute("SELECT count(*) FROM threads").fetchone()[0]
                info["codex_sqlite"] = str(s_db)
                info["codex_total_threads"] = total
                info["codex_repo_matched_threads"] = cnt
            except sqlite3.OperationalError:
                pass
    legacy_codex = CODEX_ROOT / "sessions"
    if legacy_codex.is_dir():
        jfiles = list(legacy_codex.rglob("*.jsonl"))
        if jfiles:
            info["codex_legacy_jsonl_sessions"] = len(jfiles)
    return info


def enabled_harnesses(spec: str) -> set[str]:
    if spec in ("auto", "all"):
        return {"antigravity", "claude", "codex"}
    return {s.strip().lower() for s in spec.split(",") if s.strip()}


def workspace_name_filter(raw: str) -> str:
    """`--workspace` is a name fragment matched against session paths.

    A value naming an existing directory (`.`, `~/proj`, `/abs/proj`) means that directory's
    name, exactly like the cwd default; `.` taken literally would match nearly every path.
    """
    if not raw:
        return Path.cwd().name
    as_dir = Path(raw).expanduser()
    return as_dir.resolve().name if as_dir.is_dir() else raw


def cmd_index(args: argparse.Namespace) -> int:
    harnesses = enabled_harnesses(args.harness)
    proj = args.project_id
    ws_filter = workspace_name_filter(args.workspace)
    search_terms = [
        t.strip()
        for t in (args.query.split(",") if args.query else ([ws_filter] if ws_filter else []))
        if len(t.strip()) >= 3
    ]

    all_items: list[dict[str, Any]] = []
    total_top = total_sub = total_wf = 0

    if "antigravity" in harnesses:
        items, top_n, sub_n, wf_n = index_agy_threads(
            ws_filter, proj, args.since, search_terms, args.no_cross_workspace, args.include_workflow_agents, args.limit
        )
        all_items.extend(items)
        total_top += top_n
        total_sub += sub_n
        total_wf += wf_n

    if "claude" in harnesses:
        items, top_n, sub_n = index_claude_threads(ws_filter, args.since, search_terms, args.no_cross_workspace, args.limit)
        all_items.extend(items)
        total_top += top_n
        total_sub += sub_n

    if "codex" in harnesses:
        items, top_n, sub_n = index_codex_threads(ws_filter, args.since, search_terms, args.no_cross_workspace, args.limit)
        all_items.extend(items)
        total_top += top_n
        total_sub += sub_n

    if not all_items and not (AGY_ROOT / "conversation_summaries.db").is_file() and not CLAUDE_PROJECTS.is_dir() and not latest_codex_db("state"):
        ch = detect_cross_harness_sessions(Path.cwd())
        print(f"NOTE: No local session databases found; cross-harness probe: {json.dumps(ch, ensure_ascii=False)}")
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(json.dumps({"sessions_available": False, "cross_harness": ch, "threads": []}, indent=2), encoding="utf-8")
        return 0

    all_items.sort(key=lambda x: x.get("last_modified_utc", ""), reverse=True)
    items = all_items[: args.limit]
    xws_cnt = sum(1 for x in items if x.get("cross_workspace"))
    unread_cnt = sum(1 for x in items if x.get("transcript_unreadable"))
    has_gpu = any(sum(x["gpu"].values()) > 0 for x in items)
    has_swm = any(x.get("swarm_calls", 0) > 0 or x["swarm_members"]["total"] > 0 for x in items)

    payload = {
        "generated_local": datetime.now(LOCAL_TZ).isoformat(timespec="seconds"),
        "harnesses": sorted(harnesses),
        "project_id": proj,
        "workspace_filter": ws_filter,
        "cross_workspace_count": xws_cnt,
        "unreadable_transcript_count": unread_cnt,
        "total_top_level": total_top,
        "returned_top_level": len(items),
        "truncated_by_limit": total_top > len(items),
        "total_children": total_sub,
        "total_workflow_agents": total_wf,
        "signals": {"has_gpu": has_gpu, "has_swarm": has_swm},
        "threads": items,
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    xws_note = f", {xws_cnt} cross-ws [XWS]" if xws_cnt else ""
    trunc_note = f" [TRUNCATED at --limit={args.limit}]" if total_top > len(items) else ""
    print(
        f"Indexed {len(items)}/{total_top} top-level ({total_sub} subagents, {total_wf} workflow agents{xws_note}){trunc_note} "
        f"| harnesses={','.join(sorted({x['harness'] for x in items}) or sorted(harnesses))} gpu={has_gpu} swarm={has_swm}"
    )
    if unread_cnt:
        print(
            f"NOTE: {unread_cnt} thread(s) tagged [UNREAD] have a zstd-compressed transcript this tool did not read; "
            "their step, turn, and error columns are catalog metadata only."
        )
    id_w = max([8] + [len(x["short"]) for x in items])
    hdr = f"{'#':>3} {'Hrn':6} {'ID':{id_w}} {'Window(Local)':23} {'MaxS':>4} {'U':>2} {'Ref':>3} {'Sub':>3} {'Err':>3} {'Cmt':>3} {'Cor':>3}"
    if has_gpu:
        hdr += f" {'gA/R/Q':>8}"
    if has_swm:
        hdr += f" {'Swm':>3}"
    print(hdr + " Title")
    h_short = {"antigravity": "agy", "claude": "claude", "codex": "codex"}
    for idx, x in enumerate(items, 1):
        win = f"{x['start_local']}->{x['end_local']}" if x["start_local"] else "-"
        tag = ("[XWS] " if x["cross_workspace"] else "") + ("[UNREAD] " if x.get("transcript_unreadable") else "")
        line = (
            f"{idx:3d} {h_short.get(x['harness'], x['harness'])[:6]:6} {x['short']:{id_w}} {win:23} "
            f"{x['max_step_index']:4d} {x['user_turn_count']:2d} {len(x.get('referenced_threads', [])):3d} "
            f"{x['total_subagents']:3d} {x['error_steps']:3d} {x['git']['commit']:3d} {x['correction_count']:3d}"
        )
        if has_gpu:
            g = x["gpu"]
            gstr = f"{g['apply']}/{g['release']}/{g['queue']}"
            line += f" {gstr:>8}"
        if has_swm:
            line += f" {x.get('swarm_calls', 0):3d}"
        signals = traffic_summary(x)
        print(line + f" {tag}{x['title'][:46]}" + (f" | {signals}" if signals else ""))
    return 0


def cmd_digest(args: argparse.Namespace) -> int:
    harnesses = enabled_harnesses(args.harness)
    agy_con = open_ro_sqlite(AGY_ROOT / "conversation_summaries.db") if "antigravity" in harnesses else None
    agy_meta, agy_children, agy_t2id = load_agy_catalog(agy_con) if "antigravity" in harnesses else ({}, {}, {})
    claude_files = list_claude_session_files() if "claude" in harnesses else []
    claude_map = {jf.stem: jf for jf in claude_files}
    _, codex_h_con, codex_tmap, codex_children = load_codex_catalog() if "codex" in harnesses else (None, None, {}, {})

    queue: list[tuple[str, str, Any]] = []
    seen: set[tuple[str, str]] = set()

    ambiguous = False
    for tok in (t.strip() for t in args.threads.split(",") if t.strip()):
        hits: list[tuple[str, str, Any]] = []
        if "antigravity" in harnesses:
            ids = match_thread_ids(tok, agy_meta) or ([agy_t2id[tok.lower()]] if tok.lower() in agy_t2id else [])
            hits = [("antigravity", cid, agy_meta[cid]["title"]) for cid in ids]
        if not hits and "claude" in harnesses:
            hits = [("claude", cid, claude_map[cid]) for cid in match_thread_ids(tok, claude_map)]
        if not hits and "codex" in harnesses:
            ids = match_thread_ids(tok, codex_tmap) or [
                tid for tid, info in codex_tmap.items() if info["title"].lower() == tok.lower()
            ]
            hits = [("codex", tid, codex_tmap[tid]["title"]) for tid in ids]
        if not hits:
            print(f"WARN: no conversation matched {tok!r}", file=sys.stderr)
        elif len(hits) > 1:
            ambiguous = True
            print(
                f"ERROR: {tok!r} matches {len(hits)} {hits[0][0]} threads; pass a longer prefix or the full ID:",
                file=sys.stderr,
            )
            for _, cid, extra in hits[:12]:
                print(f"  {cid}  {extra}", file=sys.stderr)
        elif hits[0][:2] not in seen:
            seen.add(hits[0][:2])
            queue.append(hits[0])

    if ambiguous:
        return 1
    if not queue:
        print("ERROR: no matching conversations resolved across enabled harnesses", file=sys.stderr)
        return 1

    args.out_dir.mkdir(parents=True, exist_ok=True)
    initial_len = len(queue)
    idx = 0
    while idx < len(queue):
        harness, cid, extra = queue[idx]
        idx += 1
        is_root_target = idx <= initial_len
        eff_min = args.min_step if is_root_target else None
        eff_max = args.max_step if is_root_target else None
        prefix = f"{idx:02d}" if is_root_target else f"ref{idx:02d}"
        out_path = args.out_dir / f"{prefix}_{cid[:8]}.txt"
        summary: dict[str, Any] = {}

        def write_digest(text: str, links: str) -> None:
            out_path.write_text(text, encoding="utf-8")
            signals = traffic_summary(summary)
            suffix = f" | {signals}" if signals else ""
            print(f"WROTE {out_path} [{harness}] ({len(text)} chars, {links}){suffix}")

        if harness == "antigravity":
            text, child_ids, ref_ids = format_agy_digest(
                cid, str(extra), agy_meta, agy_children, agy_t2id,
                eff_min, eff_max, args.max_user_chars, args.max_reply_chars, summary,
            )
            write_digest(text, f"refs={len(ref_ids)}, linked_children={len(child_ids)}")
            if args.follow_refs and is_root_target:
                for rid in ref_ids:
                    if ("antigravity", rid) not in seen and len(queue) < initial_len + args.max_followed_refs:
                        seen.add(("antigravity", rid))
                        queue.append(("antigravity", rid, agy_meta[rid]["title"]))
            if args.include_children and child_ids:
                cdir = args.out_dir / f"{prefix}_{cid[:8]}_children"
                cdir.mkdir(parents=True, exist_ok=True)
                for c_idx, child_id in enumerate(child_ids, 1):
                    ctitle = agy_meta.get(child_id, {}).get("title", "child")
                    ctext, _, _ = format_agy_digest(
                        child_id, ctitle, agy_meta, agy_children, agy_t2id,
                        None, None, args.max_user_chars, args.max_reply_chars,
                    )
                    (cdir / f"{c_idx:02d}_{child_id[:8]}.txt").write_text(ctext, encoding="utf-8")
                print(f"  + exported {len(child_ids)} child digests under {cdir}")
        elif harness == "claude":
            jpath: Path = extra
            text, sub_files = format_claude_digest(jpath, eff_min, eff_max, args.max_user_chars, args.max_reply_chars, summary)
            write_digest(text, f"linked_children={len(sub_files)}")
            if args.include_children and sub_files:
                cdir = args.out_dir / f"{prefix}_{cid[:8]}_children"
                cdir.mkdir(parents=True, exist_ok=True)
                for c_idx, sf in enumerate(sub_files, 1):
                    ctext, _ = format_claude_digest(sf, None, None, args.max_user_chars, args.max_reply_chars)
                    (cdir / f"{c_idx:02d}_{sf.stem[:14]}.txt").write_text(ctext, encoding="utf-8")
                print(f"  + exported {len(sub_files)} child digests under {cdir}")
        elif harness == "codex":
            text, child_ids = format_codex_digest(
                cid, codex_tmap, codex_children, codex_h_con,
                eff_min, eff_max, args.max_user_chars, args.max_reply_chars, summary,
            )
            write_digest(text, f"linked_children={len(child_ids)}")
            if args.include_children and child_ids:
                cdir = args.out_dir / f"{prefix}_{cid[:8]}_children"
                cdir.mkdir(parents=True, exist_ok=True)
                for c_idx, child_id in enumerate(child_ids, 1):
                    if child_id in codex_tmap:
                        ctext, _ = format_codex_digest(
                            child_id, codex_tmap, codex_children, codex_h_con,
                            None, None, args.max_user_chars, args.max_reply_chars,
                        )
                        (cdir / f"{c_idx:02d}_{child_id[:8]}.txt").write_text(ctext, encoding="utf-8")
                print(f"  + exported {len(child_ids)} child digests under {cdir}")
    return 0


def run_git(repo: Path, *git_args: str) -> tuple[int, str]:
    p = subprocess.run(["git", "-C", str(repo), *git_args], capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def find_docs_root(repo: Path) -> Path | None:
    """Pick the project's own notes folder by what it holds, because its name differs between projects."""
    docs = repo / "docs"
    if not docs.is_dir():
        return None
    folders = [d for d in sorted(docs.iterdir()) if d.is_dir() and not d.is_symlink()]
    for folder in folders:
        if (folder / "MAINLINE.md").is_file():
            return folder
    # Without a mainline file, require an index and at least two of the usual record folders.
    kinds = ("discussions", "plans", "records", "experiments", "guides")
    for folder in folders:
        if (folder / "README.md").is_file() and sum((folder / kind).is_dir() for kind in kinds) >= 2:
            return folder
    return docs


def collect_doc_files(repo: Path) -> tuple[list[Path], str | None]:
    seen: set[Path] = set()
    files: list[Path] = []
    for pat in ROOT_DOC_GLOBS:
        for fp in sorted(repo.glob(pat)):
            if fp.is_file() and fp.resolve() not in seen:
                seen.add(fp.resolve())
                files.append(fp)
    docs_root = find_docs_root(repo)
    if docs_root:
        for fp in sorted(docs_root.rglob("*.md")):
            if fp.is_file() and fp.resolve() not in seen:
                seen.add(fp.resolve())
                files.append(fp)
    root_label = str(docs_root.relative_to(repo)) if docs_root else ("root-markdown" if files else None)
    return files, root_label


def cmd_workspace(args: argparse.Namespace) -> int:
    repo = args.repo.resolve()
    rc, head = run_git(repo, "rev-parse", "--short", "HEAD")
    _, branch = run_git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    _, log_out = run_git(repo, "log", f"-n{args.commits}", "--format=%h %ad %s", "--date=format:%m-%d %H:%M")
    _, st_out = run_git(repo, "status", "--short")
    st_lines = [ln for ln in st_out.splitlines() if ln.strip()]
    mod = [ln for ln in st_lines if not ln.startswith("??")]
    untracked = [ln for ln in st_lines if ln.startswith("??")]

    doc_files, docs_label = collect_doc_files(repo)
    stale_terms = [t.strip() for t in args.stale_terms.split(",") if t.strip()]
    stale_hits = []
    for fp in doc_files:
        if stale_terms:
            rel = str(fp.relative_to(repo))
            for lno, ln in enumerate(fp.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                hit = [t for t in stale_terms if t in ln]
                if hit:
                    stale_hits.append({"file": rel, "line": lno, "terms": hit, "snippet": ln.strip()[:150]})

    pending_logs = []
    seen_log_dirs: set[Path] = set()
    log_dirs = [repo / "experiment-logs", repo / "logs", repo / "docs" / "experiments"]
    # Real folders first, so a folder that is also reachable through a link is reported once under its own name.
    log_dirs += sorted((repo / "docs").glob("*/experiments"), key=lambda d: (d.parent.is_symlink(), d))
    for log_dir in log_dirs:
        if log_dir.is_dir() and log_dir.resolve() not in seen_log_dirs:
            seen_log_dirs.add(log_dir.resolve())
            for fp in sorted(log_dir.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)[:60]:
                head_txt = fp.read_text(encoding="utf-8", errors="replace")[:8000]
                if LOG_ACTIVE_STATUS_RE.search(head_txt):
                    pending_logs.append(str(fp.relative_to(repo)))

    cross_harness = detect_cross_harness_sessions(repo, raw_repo=args.repo)
    payload = {
        "repo": str(repo),
        "is_git": rc == 0,
        "branch": branch if rc == 0 else "",
        "head": head if rc == 0 else "",
        "recent_commits": log_out.splitlines() if (rc == 0 and log_out) else [],
        "dirty": {"total": len(st_lines), "modified": len(mod), "untracked": len(untracked), "modified_files": mod[:30]},
        "docs": {"root": docs_label, "count": len(doc_files), "stale_hits": stale_hits[:100]},
        "pending_experiment_logs": pending_logs,
        "cross_harness": cross_harness,
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    git_label = f"{branch}@{head}" if rc == 0 else "non-git"
    print(f"Repo: {repo} ({git_label}) | dirty={len(st_lines)} (mod={len(mod)}, untracked={len(untracked)})")
    if doc_files:
        print(f"Docs: {len(doc_files)} markdown files (root + {docs_label}) | stale_hits={len(stale_hits)}")
    if pending_logs:
        print(f"Active/unclosed run logs ({len(pending_logs)}): {', '.join(pending_logs)}")
    if cross_harness:
        print(f"Local session stores: {json.dumps(cross_harness, ensure_ascii=False)}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_idx = sub.add_parser("index", help="Index project & cross-workspace sessions across local harnesses")
    p_idx.add_argument("--harness", default="auto", help="auto/all, or comma-separated: antigravity,claude,codex")
    p_idx.add_argument("--project-id", default=os.environ.get("ANTIGRAVITY_PROJECT_ID", ""))
    p_idx.add_argument(
        "--repo", "--workspace", "--cwd", dest="workspace", default="",
        help="Project directory, or a workspace name fragment (default: current directory)",
    )  # fmt: skip
    p_idx.add_argument("--query", default="", help="Comma-separated keywords for cross-workspace discovery")
    p_idx.add_argument("--no-cross-workspace", action="store_true", help="Disable cross-workspace discovery")
    p_idx.add_argument("--since", default="")
    p_idx.add_argument("--limit", type=int, default=120)
    p_idx.add_argument("--include-workflow-agents", action="store_true")
    p_idx.add_argument("--out", type=Path, default=None)

    p_dig = sub.add_parser("digest", help="Extract step-anchored session digests + child-subagent forensics")
    p_dig.add_argument("--harness", default="auto", help="auto/all, or comma-separated: antigravity,claude,codex")
    p_dig.add_argument("--threads", required=True, help="Comma-separated thread IDs, unique ID prefixes (as printed by index), or exact titles")
    p_dig.add_argument(
        "--repo", "--workspace", "--cwd", dest="workspace", default="",
        help="Accepted so all three subcommands take the same flag; thread IDs already identify the project",
    )  # fmt: skip
    p_dig.add_argument("--out-dir", type=Path, required=True)
    p_dig.add_argument("--min-step", type=int, default=None)
    p_dig.add_argument("--max-step", type=int, default=None)
    p_dig.add_argument("--follow-refs", action="store_true", help="Export digests for @conversation threads referenced by targets")
    p_dig.add_argument("--max-followed-refs", type=int, default=8)
    p_dig.add_argument("--include-children", action="store_true", help="Export digests for linked subagents/workflow agents")
    p_dig.add_argument("--max-user-chars", type=int, default=3500)
    p_dig.add_argument("--max-reply-chars", type=int, default=5000)

    p_ws = sub.add_parser("workspace", help="Read-only git, root+docs stale terms, unclosed logs, and cross-harness check")
    p_ws.add_argument(
        "--repo", "--workspace", "--cwd", dest="repo", type=Path, default=Path.cwd(),
        help="Project directory (default: current directory)",
    )  # fmt: skip
    p_ws.add_argument("--commits", type=int, default=25)
    p_ws.add_argument("--stale-terms", default="")
    p_ws.add_argument("--out", type=Path, default=None)

    args = ap.parse_args()
    if args.cmd == "index":
        return cmd_index(args)
    if args.cmd == "digest":
        return cmd_digest(args)
    return cmd_workspace(args)


if __name__ == "__main__":
    raise SystemExit(main())

"""The Skill Foundry chat digest: a no-model script job.

Reads the dashboard chat transcripts on disk, keeps only messages a PERSON
typed since the last run that look like a correction ("no", "make sure",
"only", "I said"...), and writes them to signals/chats-latest.json in the
bot's workspace. The daily check-in reads that one small file instead of
paging whole chats. No MCP, no network, no model, no approvals. It never
touches a skill folder. It always rewrites the digest (empty on a quiet day),
then ends silently.

ctx.message: JSON or k=v. Keys: workspace (required), lookback_hours (24),
max_items (40), sessions_dir (default: the Kiro Crew sessions folder), dry=1.
"""
from kbjob import *  # kirobot:inline

import ast as _ast

CHECK = "chat-digest"
SESSIONS = _Path(_os.path.expanduser("~")) / ".kiro" / "crew" / "sessions"

# Rows that are automation, not a person typing.
_AUTOMATION_PREFIXES = (
    "[sent by session", "[Subagent", "[auto-nudge", "[Cron", "[Continue",
    "[Kiro Crew host notice]", "[LIVE STEERING", "=== Restored Context", "[Dashboard card]",
)
# Words people use when they correct an agent. Broad on purpose: the bot,
# not this script, decides whether a quote is a skill problem.
_CUES = _re.compile(
    r"(\bno[,.!]|\bnot what\b|\bnot even\b|\bdon'?t\b|\bdo not\b|\bnever\b|\bstop\b|"
    r"\bwrong\b|\bagain\b|\binstead\b|\bmake sure\b|\balways\b|\bonly\b|\bsorry\b|"
    r"\bi said\b|\bshould(n'?t)? (have|be)\b|\bwhy (is|did|are|does)\b|\bremove\b|"
    r"\bbefore (you|telling|publish)\b|\bkeep going\b)",
    _re.IGNORECASE,
)


def _author_kind(meta):
    if not meta:
        return ""
    try:
        m = _ast.literal_eval(meta) if isinstance(meta, str) else meta
        return ((m or {}).get("author") or {}).get("kind", "") or ""
    except Exception:
        return ""


def _title(path):
    try:
        with path.open(encoding="utf-8", errors="replace") as f:
            first = _json.loads(f.readline() or "{}")
        return str(first.get("title") or path.stem)[:80]
    except Exception:
        return path.stem[:80]


def collect(since, max_items, sessions_dir):
    """(items, newest_ts) for human correction-like rows newer than *since*."""
    since_epoch = _dt.datetime.fromisoformat(since.replace("Z", "+00:00")).timestamp()
    items, newest = [], since
    for path in sorted(sessions_dir.glob("dashboard_*.jsonl")):
        try:
            if path.stat().st_mtime < since_epoch:
                continue
        except OSError:
            continue
        title, last_assistant = None, ""
        with path.open(encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    row = _json.loads(line)
                except ValueError:
                    continue
                role, content = row.get("role"), row.get("content")
                if not isinstance(content, str):
                    continue
                if role == "assistant":
                    last_assistant = content
                    continue
                ts = row.get("ts") or ""
                if role != "user" or ts <= since or content.startswith(_AUTOMATION_PREFIXES):
                    continue
                if _author_kind(row.get("meta")) == "system":
                    continue
                newest = max(newest, ts)
                if not _CUES.search(content):
                    continue
                if title is None:
                    title = _title(path)
                items.append({"session": path.stem, "title": title, "ts": ts,
                              "quote": content[:600], "after_assistant": last_assistant[-300:]})
    items.sort(key=lambda i: i["ts"])
    return items[-max_items:], newest


def run(ctx):
    opts = kb_opts(ctx, {"lookback_hours": 24, "max_items": 40})
    ws = kb_workspace(opts)
    sessions = _Path(_os.path.expanduser(str(opts.get("sessions_dir") or SESSIONS)))
    if ws is None and not opts["dry"]:
        raise Skip()
    state = kb_read_json(ws / "state" / "chat_digest_state.json", {}) if ws else {}
    since = state.get("last_ts") or kb_iso(kb_now() - _dt.timedelta(hours=int(opts["lookback_hours"])))
    items, newest = collect(since, int(opts["max_items"]), sessions)
    text = f"CHAT DIGEST since {since}: {len(items)} correction-like message(s)"
    if opts["dry"]:
        kb_finish(ctx, opts, None, CHECK, text + " (dry run: counts only, no quotes)", False)
    kb_write_json(ws / "signals" / "chats-latest.json", {"generated_at": kb_iso(kb_now()), "since": since,
                                                         "count": len(items), "items": items})
    kb_write_json(ws / "state" / "chat_digest_state.json", {"last_ts": newest})
    raise Skip()

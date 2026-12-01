#!/usr/bin/env python3
"""Build and check .kirobot bundles.

    python3 tools/pack.py --all                 # check, then build dist/<key>.kirobot for every bot
    python3 tools/pack.py supernova             # one bot
    python3 tools/pack.py --check --all         # check only, write nothing
    python3 tools/pack.py --check --bot-dir X   # check a bot folder anywhere (tests use this)

A bundle is bots/<key>/ plus the common/ parts its kirobot.json maps in, plus
the skills it lists from skills/. Script jobs get common/jobs/kbjob.py pasted
where they say `from kbjob import *  # kirobot:inline`.

The check refuses (exit 1) on: a bad manifest, a listed file that is missing
or an unlisted one that is present, a dashboard field the page reads but the
model lacks (or the reverse), credentials, credential paths, memory or chat
files, chat transcript rows, absolute home paths, email addresses, personal
names, and every entry of your local denylist. See FORMAT.md.

Local denylist: denylist.local.json at the repo root (git-ignored), or the
file $KIROBOT_DENYLIST names. The format is in denylist.example.json.
"""
from __future__ import annotations

import argparse
import ast
import getpass
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import zipfile
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOTS, COMMON, SKILLS, DIST = ROOT / "bots", ROOT / "common", ROOT / "skills", ROOT / "dist"
LOCAL_DENYLIST = ROOT / "denylist.local.json"
DENY_KEYS = ("names", "terms", "terms_case_sensitive", "substrings", "patterns")

FORMAT_VERSION = 1
PLACEHOLDERS = {"PROJECT", "TIMEZONE", "USER", "WORKSPACE", "BOT", "SLOT"}
CHECK_IN_KEYS = {"daily", "weekly", "monthly", "heartbeat", "interval", "time", "weekday", "month_day"}
HEARTBEAT_INTERVALS = (30, 60, 120, 240)
CAPABILITY_KEYS = {"needs_servers", "deny_servers", "auto_approve_reads"}
JOB_KEYS = {"name", "kind", "file", "function", "cron_expr", "timezone", "message", "timeout", "timeout_secs",
            "minimal_context", "persistent_session", "hide_in_chat", "silent", "strict_schedule", "hourly",
            "member_bound", "about"}
TOP_KEYS = {"format", "format_version", "key", "version", "name", "goal", "description", "triggers", "model",
            "check_ins", "capabilities", "placeholders", "common", "jobs", "files", "skills", "skill_needs", "packed"}
NOTES_MAX = 4000          # a bot's notes (save_notes) cap: briefing.md must fit
AGENT_PROMPT_MAX = 8000
WORK_HOURS = range(7, 20)
INLINE = re.compile(r"^from kbjob import \*  # kirobot:inline$", re.M)

SECRET_PATTERNS = [
    ("AWS access key id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("AWS secret key name", re.compile(r"secret[_-]access[_-]key", re.I)),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{20,}")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.")),
    ("HTTP cookie header", re.compile(r"(?im)^\s*(?:set-)?cookie:\s*\S+=")),
    ("bearer token", re.compile(r"\bbearer\s+[A-Za-z0-9._~+/=-]{20,}", re.I)),
    ("assigned secret", re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password|passwd)\b\s*[=:]\s*[\"']?[A-Za-z0-9._~+/=-]{20,}")),
    ("credential path", re.compile(r"~/\.(?:aws|ssh)\b|\$HOME/\.(?:aws|ssh)\b|\bid_(?:rsa|ed25519|ecdsa)\b")),
]
HOME_PATH = re.compile(r"(?<![\w.])(?:/local)?/home/[A-Za-z0-9_.-]+|/Users/[A-Za-z0-9_.-]+|[A-Za-z]:\\\\?Users\\\\?[A-Za-z0-9_.-]+")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b")
# Reserved names (RFC 2606, RFC 6761) are never a real mailbox, so examples and tests may use them.
SAFE_EMAIL_DOMAIN = re.compile(r"(?:^|\.)(?:example\.(?:com|org|net)|example|invalid|test|localhost)$", re.I)
MEMORY_NAME = re.compile(r"(?:^|/)(?:memory|memories|memory_stores?|sessions?|chats?|transcripts?|history)(?:/|\.|$)|"
                         r"\.(?:jsonl|sqlite3?|db)$|(?:^|/)MEMORY\.md$", re.I)
CHAT_ROW = re.compile(r"^\s*\{\s*\"role\"\s*:\s*\"(?:user|assistant|system)\"", re.M)
PLACEHOLDER = re.compile(r"\{\{([A-Z_]+)\}\}")


class Problems(list):
    def add(self, where: str, what: str) -> None:
        self.append(f"{where}: {what}")


# ---------- names this machine knows, and the local denylist ----------

def local_denylist() -> dict[str, list[str]]:
    """Your own terms, never shipped: denylist.local.json, or the file $KIROBOT_DENYLIST names.

    A file that is named but missing or broken stops the run: a gate that silently turns off is worse than none.
    """
    named = os.environ.get("KIROBOT_DENYLIST", "")
    path = Path(os.path.expanduser(named)) if named else LOCAL_DENYLIST
    if not path.is_file():
        if named:
            raise SystemExit(f"KIROBOT_DENYLIST={named}: no such file")
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise SystemExit(f"{path.name}: not valid JSON ({e})")
    if not isinstance(data, dict):
        raise SystemExit(f"{path.name}: must be a JSON object with keys {', '.join(DENY_KEYS)}")
    out = {k: [str(x) for x in data.get(k) or [] if str(x).strip()] for k in DENY_KEYS}
    for raw in out["patterns"]:
        try:
            re.compile(raw)
        except re.error as e:
            raise SystemExit(f"{path.name}: bad pattern {raw!r} ({e})")
    return out


def personal_names() -> tuple[set[str], set[str]]:
    """(case-insensitive names, case-sensitive names). Read at run time, never stored."""
    ci, cs = set(), set(local_denylist().get("names", []))
    try:
        ci.add(getpass.getuser())
    except Exception:
        pass
    try:
        import pwd
        gecos = pwd.getpwuid(os.getuid()).pw_gecos.split(",")[0]
        cs.update(w for w in re.findall(r"[A-Za-z][A-Za-z'-]+", gecos))
    except Exception:
        pass
    try:
        out = subprocess.run(["git", "config", "--global", "user.name"], capture_output=True, text=True, timeout=5).stdout
        cs.update(re.findall(r"[A-Za-z][A-Za-z'-]+", out))
    except Exception:
        pass
    extra = os.environ.get("KIROBOT_DENY_NAMES", "")
    cs.update(n.strip() for n in extra.split(",") if n.strip())
    ci = {n for n in ci if len(n) >= 3}
    cs = {n for n in cs if len(n) >= 3}
    return ci, cs


def word_re(words, flags=0) -> re.Pattern[str] | None:
    words = sorted({w for w in words if w}, key=len, reverse=True)
    if not words:
        return None
    return re.compile(r"(?<![A-Za-z0-9])(?:" + "|".join(re.escape(w) for w in words) + r")(?![A-Za-z0-9])", flags)


def substring_re(words, flags=0) -> re.Pattern[str] | None:
    words = sorted({w for w in words if w}, key=len, reverse=True)
    if not words:
        return None
    return re.compile("|".join(re.escape(w) for w in words), flags)


def scanners() -> list[tuple[str, re.Pattern[str], bool]]:
    """(label, pattern, show the hit) for personal names and the local denylist."""
    ci_names, cs_names = personal_names()
    deny = local_denylist()
    out = [("personal name", word_re(ci_names, re.I), False), ("personal name", word_re(cs_names), False),
           ("denylisted term", word_re(deny.get("terms", []), re.I), True),
           ("denylisted term", word_re(deny.get("terms_case_sensitive", [])), True),
           ("denylisted term", substring_re(deny.get("substrings", []), re.I), True)]
    out += [("denylisted pattern", re.compile(p), True) for p in deny.get("patterns", [])]
    return [(label, pat, show) for label, pat, show in out if pat]


# ---------- building the file set ----------

def load_manifest(bot: Path, probs: Problems) -> dict | None:
    p = bot / "kirobot.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        probs.add("kirobot.json", "missing")
    except ValueError as e:
        probs.add("kirobot.json", f"not valid JSON ({e})")
    return None


def skill_manifest() -> dict:
    try:
        return json.loads((SKILLS / "manifest.json").read_text(encoding="utf-8")).get("skills", {})
    except (OSError, ValueError):
        return {}


def resolve_skills(m: dict, key: str, probs: Problems) -> dict[str, Path]:
    """Skill name -> folder for every entry in `skills` (globs over skills/<group>/*)."""
    out: dict[str, Path] = {}
    meta = skill_manifest()
    for spec in m.get("skills", []):
        group, _, pat = str(spec).rpartition("/")
        base = SKILLS / group if group else SKILLS
        hits = sorted(d for d in base.iterdir() if d.is_dir() and fnmatch(d.name, pat)) if base.is_dir() else []
        if not hits:
            probs.add("skills", f"{spec}: no such skill folder")
        for d in hits:
            info = meta.get(d.name, {})
            named = "*" not in pat
            if not named and (info.get("project_specific") or info.get("managed")):
                continue  # a glob never pulls in a project-specific or managed skill
            if not (d / "SKILL.md").is_file():
                probs.add("skills", f"{spec}: {d.name} has no SKILL.md")
                continue
            out[d.name] = d
    return out


def bundle_files(bot: Path, m: dict, probs: Problems) -> dict[str, bytes]:
    """Bundle-relative path -> bytes, for the bot's own files and its common parts."""
    files: dict[str, bytes] = {}
    for rel, src in (m.get("common") or {}).items():
        p = COMMON / src
        if not p.is_file():
            probs.add(f"common/{src}", "missing")
            continue
        files[rel] = p.read_bytes()
    for p in sorted(bot.rglob("*")):
        if p.is_dir() or "__pycache__" in p.parts or p.suffix == ".pyc" or p.name == "kirobot.json":
            continue
        rel = p.relative_to(bot).as_posix()
        if rel in files:
            probs.add(rel, "present in the bot folder and mapped from common/; keep one copy")
        files[rel] = p.read_bytes()
    kb = (COMMON / "jobs" / "kbjob.py").read_text(encoding="utf-8")
    for rel, data in list(files.items()):
        if rel.endswith(".py") and INLINE.search(data.decode("utf-8", "replace")):
            files[rel] = INLINE.sub(lambda _: kb.rstrip("\n"), data.decode("utf-8")).encode("utf-8")
    return files


# ---------- checks ----------

def check_manifest(m: dict, key: str, probs: Problems) -> None:
    def need_str(k, lo, hi):
        v = m.get(k)
        if not isinstance(v, str) or not (lo <= len(v.strip()) <= hi):
            probs.add("kirobot.json", f"{k} must be text of {lo}-{hi} characters (got {len(v) if isinstance(v, str) else type(v).__name__})")
    for k in set(m) - TOP_KEYS:
        probs.add("kirobot.json", f"unknown key {k!r}")
    if m.get("format") != "kirobot" or m.get("format_version") != FORMAT_VERSION:
        probs.add("kirobot.json", f"format must be 'kirobot' version {FORMAT_VERSION}")
    if m.get("key") != key or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", str(m.get("key"))):
        probs.add("kirobot.json", f"key must be the folder name {key!r} ([a-z0-9-], 40 max)")
    need_str("name", 1, 24)
    need_str("goal", 1, 200)
    need_str("description", 1, 1000)
    need_str("version", 1, 20)
    if not isinstance(m.get("triggers", []), list) or not all(isinstance(t, str) and 0 < len(t) <= 200 for t in m.get("triggers", [])):
        probs.add("kirobot.json", "triggers must be a list of short strings")
    if not isinstance(m.get("model", ""), str):
        probs.add("kirobot.json", "model must be a string")
    ci = m.get("check_ins", {})
    if not isinstance(ci, dict):
        probs.add("kirobot.json", "check_ins must be an object")
        ci = {}
    for k, v in ci.items():
        if k not in CHECK_IN_KEYS:
            probs.add("check_ins", f"unknown key {k!r}")
        elif k in ("daily", "weekly", "monthly", "heartbeat") and not isinstance(v, bool):
            probs.add("check_ins", f"{k} must be true or false")
    if "interval" in ci and ci["interval"] not in HEARTBEAT_INTERVALS:
        probs.add("check_ins", f"interval must be one of {HEARTBEAT_INTERVALS} minutes")
    if "time" in ci and not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", str(ci["time"])):
        probs.add("check_ins", "time must be HH:MM")
    if "weekday" in ci and not (isinstance(ci["weekday"], int) and 0 <= ci["weekday"] <= 6):
        probs.add("check_ins", "weekday must be 0 (Sunday) to 6")
    if "month_day" in ci and not (isinstance(ci["month_day"], int) and 1 <= ci["month_day"] <= 28):
        probs.add("check_ins", "month_day must be 1 to 28")
    caps = m.get("capabilities", {})
    for k, v in caps.items() if isinstance(caps, dict) else []:
        if k not in CAPABILITY_KEYS or not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            probs.add("capabilities", f"{k} must be one of {sorted(CAPABILITY_KEYS)} and a list of strings")
    for p in m.get("placeholders", []):
        if p not in PLACEHOLDERS:
            probs.add("placeholders", f"{p} is not one of {sorted(PLACEHOLDERS)}")


def cron_ok(expr: str, hourly: bool) -> str | None:
    f = str(expr).split()
    if len(f) != 5:
        return "cron_expr needs 5 fields"
    minute, hour = f[0], f[1]
    if not re.fullmatch(r"\d{1,2}", minute) or int(minute) > 59:
        return "minute must be one number (no */n): one run per hour at most"
    hours = []
    for part in hour.split(","):
        m = re.fullmatch(r"(\d{1,2})(?:-(\d{1,2}))?", part)
        if not m:
            return "hour must be numbers or a range, never * or */n"
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        hours += list(range(a, b + 1))
    if any(h not in WORK_HOURS for h in hours):
        return f"hours must fall in work hours {WORK_HOURS.start}-{WORK_HOURS.stop - 1}"
    if len(hours) > 1 and not hourly:
        return "more than one run a day: set \"hourly\": true only when the job really is hourly"
    return None


def check_jobs(m: dict, files: dict[str, bytes], probs: Problems) -> None:
    names = set()
    for j in m.get("jobs", []):
        where = f"job {j.get('name')!r}"
        for k in set(j) - JOB_KEYS:
            probs.add(where, f"unknown key {k!r}")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", str(j.get("name", ""))) or j.get("name") in names:
            probs.add(where, "name must be unique [a-z0-9-]")
        names.add(j.get("name"))
        if j.get("kind") not in ("script", "agent"):
            probs.add(where, "kind must be script or agent")
            continue
        rel = j.get("file", "")
        if rel not in files:
            probs.add(where, f"file {rel!r} is not in the bundle")
            continue
        err = cron_ok(j.get("cron_expr", ""), bool(j.get("hourly")))
        if err:
            probs.add(where, err)
        for k in ("minimal_context", "persistent_session", "hide_in_chat", "silent", "strict_schedule", "hourly", "member_bound"):
            if k in j and not isinstance(j[k], bool):
                probs.add(where, f"{k} must be true or false")
        for k, hi in (("timeout", 3600), ("timeout_secs", 86400)):
            if k in j and not (isinstance(j[k], int) and 0 <= j[k] <= hi):
                probs.add(where, f"{k} must be 0..{hi}")
        if j["kind"] == "script":
            if not rel.endswith(".py"):
                probs.add(where, "a script job's file is a .py")
                continue
            src = files[rel].decode("utf-8", "replace")
            try:
                tree = ast.parse(src, rel)
            except SyntaxError as e:
                probs.add(where, f"does not compile: {e}")
                continue
            fn = j.get("function", "run")
            defs = {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
            if fn not in defs:
                probs.add(where, f"function {fn!r} not defined at top level")
            elif isinstance(defs[fn], ast.AsyncFunctionDef):
                probs.add(where, f"{fn} is async; script jobs must be sync")
            if "kbjob" in src and INLINE.search(src):
                probs.add(where, "kbjob was not inlined")
            if not isinstance(j.get("message", ""), str):
                probs.add(where, "message must be a string (ctx.message)")
        else:
            if not rel.endswith(".md"):
                probs.add(where, "an agent job's file is the prompt, a .md")
            elif len(files[rel].decode("utf-8", "replace")) > AGENT_PROMPT_MAX:
                probs.add(where, f"prompt over {AGENT_PROMPT_MAX} characters")


def dashboard_fields(files: dict[str, bytes], probs: Problems) -> tuple[set, set] | None:
    model, view = files.get("dashboard/model.json"), files.get("dashboard/view.html")
    if model is None and view is None:
        return None
    if model is None or view is None:
        probs.add("dashboard", "needs both model.json and view.html")
        return None
    try:
        declared = set(json.loads(model)["types"])
    except (ValueError, KeyError, TypeError) as e:
        probs.add("dashboard/model.json", f"not a model with 'types' ({e})")
        return None
    html = view.decode("utf-8", "replace")
    read = set(re.findall(r"""(?:\bsub|\.subscribe)\(\s*['"]([A-Za-z0-9_.]+)['"]""", html))
    read |= set(re.findall(r"""data-dashboard-field=["']([A-Za-z0-9_.]+)["']""", html))
    for f in sorted(read - declared):
        probs.add("dashboard", f"view reads {f!r} but the model does not declare it")
    for f in sorted(declared - read):
        probs.add("dashboard", f"model declares {f!r} but the view never reads it")
    return declared, read


def scan_files(files: dict[str, bytes], probs: Problems, placeholders: bool = True) -> None:
    """The generic checks, for any set of text files: bundles, skills/ and every tracked file (tests)."""
    pats = scanners()
    for rel, data in sorted(files.items()):
        if MEMORY_NAME.search(rel):
            probs.add(rel, "looks like a memory or chat file")
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = None
        if text is None or "\x00" in text:
            probs.add(rel, "binary file: a bundle holds text only")
            continue

        def at(mt):
            return f"{rel}:{text.count(chr(10), 0, mt.start()) + 1}"
        if len(CHAT_ROW.findall(text)) >= 3:
            probs.add(rel, "holds chat transcript rows")
        for label, pat in SECRET_PATTERNS:
            for mt in pat.finditer(text):
                probs.add(at(mt), f"{label} found")
        for mt in HOME_PATH.finditer(text):
            probs.add(at(mt), "absolute home path")
        for mt in EMAIL.finditer(text):
            if not SAFE_EMAIL_DOMAIN.search(mt.group(1)):
                probs.add(at(mt), "email address")
        for label, pat, show in pats:
            for mt in pat.finditer(text):
                probs.add(at(mt), f"{label} {mt.group(0)!r}" if show else label)
        if placeholders:
            for ph in PLACEHOLDER.findall(text):
                if ph not in PLACEHOLDERS:
                    probs.add(rel, f"unknown placeholder {{{{{ph}}}}}")


def check_bot(bot: Path) -> tuple[Problems, dict | None, dict[str, bytes], dict]:
    probs, key = Problems(), bot.name
    m = load_manifest(bot, probs)
    if m is None:
        return probs, None, {}, {}
    check_manifest(m, key, probs)
    files = bundle_files(bot, m, probs)
    listed = list(m.get("files", []))
    if len(listed) != len(set(listed)):
        probs.add("files", "a file is listed twice")
    for rel in listed:
        if rel not in files:
            probs.add("files", f"{rel} is listed but missing")
    for rel in files:
        if rel not in listed:
            probs.add("files", f"{rel} is in the bundle but not listed")
    for need in ("briefing.md", "RULES.md"):
        if need not in files:
            probs.add(need, "required")
    if "briefing.md" in files and len(files["briefing.md"].decode("utf-8")) > NOTES_MAX:
        probs.add("briefing.md", f"{len(files['briefing.md'].decode('utf-8'))} characters; a bot's notes hold {NOTES_MAX}")
    check_jobs(m, files, probs)
    dashboard_fields(files, probs)
    skills = resolve_skills(m, key, probs)
    for name, folder in skills.items():
        for p in sorted(folder.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
                files[f"skills/{name}/{p.relative_to(folder).as_posix()}"] = p.read_bytes()
    scan_files({**files, "kirobot.json": (bot / "kirobot.json").read_bytes()}, probs)  # the manifest too
    return probs, m, files, {"skills": sorted(skills)}


def build_zip(key: str, m: dict, files: dict[str, bytes], extra: dict, out: Path) -> Path:
    m = dict(m)
    m["skills"] = extra["skills"]
    m["packed"] = {"sha256": {rel: hashlib.sha256(d).hexdigest() for rel, d in sorted(files.items())}}
    out.mkdir(parents=True, exist_ok=True)
    dest = out / f"{key}.kirobot"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        def put(rel, data, mode=0o644):
            zi = zipfile.ZipInfo(f"{key}/{rel}", date_time=(2026, 1, 1, 0, 0, 0))
            zi.external_attr = (mode & 0xFFFF) << 16
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)
        put("kirobot.json", (json.dumps(m, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
        for rel, data in sorted(files.items()):
            put(rel, data, 0o755 if rel.endswith((".py", ".sh")) and rel.startswith("skills/") else 0o644)
    dest.write_bytes(buf.getvalue())
    return dest


def skill_tree_files() -> dict[str, bytes]:
    return {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in sorted(SKILLS.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true", help="validate and scan only; write nothing")
    ap.add_argument("--bot-dir", action="append", default=[], help="a bot folder outside bots/")
    ap.add_argument("--out", default=str(DIST))
    a = ap.parse_args(argv)
    dirs = [BOTS / k for k in a.keys] + [Path(d).resolve() for d in a.bot_dir]
    if a.all:
        dirs += sorted(d for d in BOTS.iterdir() if d.is_dir())
    if not dirs:
        ap.error("name a bot, --all or --bot-dir")
    bad = 0
    if a.all:
        tree = skill_tree_files()
        sp = Problems()
        scan_files(tree, sp, placeholders=False)
        if sp:
            bad += 1
            print(f"REFUSED skills/: {len(sp)} problem(s)")
            for p in sp[:40]:
                print("  -", p)
        else:
            print(f"OK skills/: {len(tree)} files scanned for credentials, credential paths, home paths, emails, "
                  "memory files, personal names and local denylist terms")
    for bot in dirs:
        probs, m, files, extra = check_bot(bot)
        if probs:
            bad += 1
            print(f"REFUSED {bot.name}: {len(probs)} problem(s)")
            for p in probs[:40]:
                print("  -", p)
            if len(probs) > 40:
                print(f"  ... {len(probs) - 40} more")
            continue
        size = sum(len(d) for d in files.values())
        print(f"OK {bot.name}: {len(files)} files, {size} bytes, {len(m.get('jobs', []))} jobs, "
              f"{len(extra['skills'])} skills")
        if not a.check:
            print("  ->", build_zip(bot.name, m, files, extra, Path(a.out)).relative_to(ROOT) if Path(a.out).resolve().is_relative_to(ROOT)
                  else build_zip(bot.name, m, files, extra, Path(a.out)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# ---- kirobot job helpers (common/jobs/kbjob.py, inlined by tools/pack.py) ----
# One copy for every script job. pack.py pastes this file where a job says
# `from kbjob import *  # kirobot:inline`, so each installed job is one file.
# Rules for every job: sync only, read ctx.message, end with Skip / Report.
import datetime as _dt
import json as _json
import os as _os
import re as _re
import shutil as _shutil
import subprocess as _subprocess
from pathlib import Path as _Path

try:  # inside the gateway
    from kiro_crew.cron_script import Done, Report, Skip
except Exception:  # tests, or a plain python run
    class Skip(Exception):
        pass

    class Done(Exception):
        pass

    class Report(Exception):
        pass


def kb_opts(ctx, defaults):
    """ctx.message as options: a JSON object, or `k=v` pairs ("dry=1 workspace=~/w")."""
    opts = dict(defaults)
    raw = (getattr(ctx, "message", "") or "").strip()
    if raw.startswith("{"):
        try:
            got = _json.loads(raw)
            if isinstance(got, dict):
                opts.update(got)
        except ValueError:
            pass
    else:
        for part in _re.split(r"[\s,;]+", raw):
            if "=" in part:
                k, v = part.split("=", 1)
                opts[k.strip()] = v.strip()
    opts["dry"] = str(opts.get("dry", "")).lower() in ("1", "true", "yes")
    return opts


def kb_now():
    return _dt.datetime.now(_dt.timezone.utc)


def kb_iso(t):
    return t.astimezone(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def kb_parse_time(s):
    if not s:
        return None
    try:
        return _dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def kb_age_days(s, now=None):
    t = kb_parse_time(s)
    if t is None:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=_dt.timezone.utc)
    return round(((now or kb_now()) - t).total_seconds() / 86400, 1)


def kb_workspace(opts):
    """The bot's workspace: opts["workspace"] or $KIROBOT_WORKSPACE. None when unset."""
    ws = opts.get("workspace") or _os.environ.get("KIROBOT_WORKSPACE") or ""
    if not ws or "{{" in ws:
        return None
    return _Path(_os.path.expanduser(ws))


def kb_project(ws, opts):
    """project/config.json, written by the bot during setup. Options win over it."""
    cfg = {}
    if ws is not None:
        try:
            cfg = _json.loads((ws / "project" / "config.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            cfg = {}
    if opts.get("repo"):
        cfg["repos"] = [opts["repo"]]
    if "gh" in opts:
        cfg["gh"] = str(opts["gh"]).lower() in ("1", "true", "yes")
    cfg["repos"] = [str(_Path(_os.path.expanduser(r))) for r in cfg.get("repos") or [] if isinstance(r, str)]
    return cfg


def kb_run(cmd, cwd=None, timeout=20):
    """Run a read-only command. Returns stdout, or None when it failed or is missing."""
    if _shutil.which(cmd[0]) is None:
        return None
    try:
        p = _subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, _subprocess.SubprocessError):
        return None
    return p.stdout if p.returncode == 0 else None


def kb_git(repo, *args, timeout=20):
    return kb_run(["git", "-C", repo, *args], timeout=timeout)


def kb_gh_json(repo, args, timeout=30):
    """A public `gh` read, as JSON. None when gh is absent, not signed in, or fails."""
    out = kb_run(["gh", *args], cwd=repo, timeout=timeout)
    if out is None:
        return None
    try:
        return _json.loads(out or "null")
    except ValueError:
        return None


def kb_default_branch(repo, cfg):
    if cfg.get("default_branch"):
        return cfg["default_branch"]
    ref = kb_git(repo, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    if ref and ref.strip():
        return ref.strip().split("/", 1)[-1]
    for name in ("main", "trunk", "develop"):
        if kb_git(repo, "rev-parse", "--verify", "--quiet", "refs/heads/" + name) is not None:
            return name
    head = kb_git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    return head.strip() if head else "HEAD"


def kb_read_json(path, default):
    try:
        return _json.loads(_Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def kb_write_json(path, data):
    path = _Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(_json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    _os.replace(tmp, path)


def kb_write_report(ws, check, text, now=None):
    """runs/<check>/<YYYY-MM-DD>.md in the bot's workspace, so no report is lost."""
    day = (now or kb_now()).strftime("%Y-%m-%d")
    path = ws / "runs" / check / (day + ".md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    return path


def kb_finish(ctx, opts, ws, check, text, changed):
    """One exit for every job. dry=1 shows the text and writes nothing."""
    if opts.get("dry"):
        ctx.notify("[dry run, nothing written]\n" + text)
        raise Skip()
    if ws is not None:
        kb_write_report(ws, check, text)
    if changed:
        raise Report(text)
    raise Skip()
# ---- end kirobot job helpers ----

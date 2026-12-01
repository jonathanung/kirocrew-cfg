"""Formal Verifier hourly round: a no-model gate in front of the bot's own chat.

The round itself needs the bot's tools (Lean, specs, dashboard), so this script
only decides whether to start it, then hands it to the bot's chat:
  1. Work hours only: skip outside work_days / work_hours (default Mon-Fri 9-18,
     the job's own time zone; the cron line already limits it too).
  2. Login check: `git ls-remote` on the first repo in project/config.json (or
     `remote`). If it fails, skip the round and alert ONCE; stay quiet until it
     works again, then say so once and carry on.
  3. Hand the round (kirobot/jobs/hourly-round.md) to the bot's chat with
     ctx.send_to_session(slot). Register this job without a member binding:
     a bot-bound script job may not message a session.

ctx.message: JSON or k=v. Keys: workspace (required), slot (the bot's chat),
timezone, work_days ("1-5", 0=Sunday), work_hours ("9-18", end exclusive),
remote (a git URL or repo path), login_check ("on"|"off"), dry=1.
"""
from kbjob import *  # kirobot:inline

CHECK = "fv-round"


def _range(spec, default):
    try:
        a, _, b = str(spec or default).partition("-")
        return int(a), int(b or a)
    except ValueError:
        return _range(default, default)


def _local_now(tz):
    try:
        from zoneinfo import ZoneInfo
        return kb_now().astimezone(ZoneInfo(tz)) if tz and "{{" not in tz else kb_now().astimezone()
    except Exception:
        return kb_now().astimezone()


def in_work_hours(now, days, hours):
    d0, d1 = _range(days, "1-5")
    h0, h1 = _range(hours, "9-18")
    weekday = (now.weekday() + 1) % 7  # cron style: 0=Sunday
    return d0 <= weekday <= d1 and h0 <= now.hour < h1


def login_ok(target):
    """(ok, detail). ls-remote reaches the remote, so it fails when the login is down."""
    if not target:
        return True, "no repo to check; login check skipped"
    if _Path(_os.path.expanduser(target)).is_dir():
        url = kb_git(_os.path.expanduser(target), "remote", "get-url", "origin")
        if not url:
            return True, "repo has no origin; login check skipped"
        target = url.strip()
    out = kb_run(["git", "ls-remote", "--exit-code", "-q", target, "HEAD"], timeout=30)
    if out is None and _shutil.which("git") is not None:
        # --exit-code 2 means "reached, no HEAD": still a working login.
        try:
            p = _subprocess.run(["git", "ls-remote", target, "HEAD"], capture_output=True, text=True, timeout=30)
            return p.returncode == 0, (p.stderr.strip().splitlines() or ["git ls-remote failed"])[-1][:160]
        except (OSError, _subprocess.SubprocessError) as e:
            return False, str(e)[:160]
    return out is not None, "ok" if out is not None else "git is not installed"


def run(ctx):
    opts = kb_opts(ctx, {"work_days": "1-5", "work_hours": "9-18", "login_check": "on"})
    ws = kb_workspace(opts)
    cfg = kb_project(ws, opts)
    now = _local_now(opts.get("timezone") or cfg.get("timezone") or "")
    if not in_work_hours(now, opts["work_days"], opts["work_hours"]):
        kb_finish(ctx, opts, None, CHECK, f"fv-round: outside work hours ({now.strftime('%a %H:%M')}); skipped.", False)
    state_path = ws / "state" / "fv-round.json" if ws else None
    state = kb_read_json(state_path, {}) if state_path else {}
    target = opts.get("remote") or (cfg.get("repos") or [None])[0]
    ok, detail = (True, "login check off") if str(opts["login_check"]).lower() == "off" else login_ok(target)
    if not ok:
        first = not state.get("login_down")
        if state_path and not opts["dry"]:
            kb_write_json(state_path, {"login_down": True, "since": state.get("since") or kb_iso(kb_now()), "detail": detail})
        text = ("Formal Verifier: login looks down (git ls-remote failed: " + detail + "). "
                "Sign in again with your usual login command. The next round starts by itself; until then rounds are skipped.")
        kb_finish(ctx, opts, None, CHECK, text, first)
    recovered = bool(state.get("login_down"))
    if state_path and not opts["dry"] and recovered:
        kb_write_json(state_path, {"login_down": False, "since": None, "detail": "ok"})
    round_file = ws / "kirobot" / "jobs" / "hourly-round.md" if ws else None
    try:
        round_text = round_file.read_text(encoding="utf-8").strip() if round_file else ""
    except OSError:
        round_text = ""
    if not round_text:
        round_text = "Hourly round: follow the HOURLY section of your notes."
    slot = str(opts.get("slot") or "")
    if opts["dry"]:
        kb_finish(ctx, opts, None, CHECK, f"fv-round: would send the round to {'the bot chat' if slot else 'NO SLOT SET'} "
                  f"({len(round_text)} chars); login: {detail}", False)
    if not slot or "{{" in slot:
        raise Report("Formal Verifier hourly job: no chat slot set in its message. Re-run the install step that fills {{SLOT}}.")
    receipt = ctx.send_to_session(slot, "[Hourly round] " + round_text)
    if not (isinstance(receipt, dict) and receipt.get("ok")):
        raise RuntimeError(f"send_to_session refused: {receipt}")
    if recovered:
        raise Report("Formal Verifier: login works again; the hourly round is back on.")
    raise Skip()

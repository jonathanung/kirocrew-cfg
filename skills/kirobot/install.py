#!/usr/bin/env python3
"""Install helper for .kirobot bundles. Creates no bot and schedules no job.

  install.py plan  <file.kirobot> [--dry-run] [--stage DIR] [--set K=V]...
      Verify the bundle, unpack it to a staging folder, print the card plan.
      --dry-run reads the zip in memory and writes nothing.
  install.py where <bot key> [--home DIR]
      Read-only: the bot's workspace folder and chat slot, from the Kiro Crew config.
  install.py place <staging dir> --workspace DIR [--skills a,b|all] [--set K=V]... [--dry-run]
      Copy the kit into <workspace>/kirobot/ (placeholders filled) and the picked
      skills into <workspace>/skills/. Run only after the bot exists and the user OKs it.
  install.py job <staging dir> <job> --workspace DIR [--slot S] [--member KEY] [--crons-dir DIR] [--set K=V]... [--dry-run]
      For ONE job the user OKed: copy a script job into the crons folder and print
      the exact cron_add arguments. An agent job only prints them.

Placeholders: {{PROJECT}} {{TIMEZONE}} {{USER}} {{WORKSPACE}} {{BOT}} {{SLOT}}.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path, PurePosixPath

PLACEHOLDER = re.compile(r"\{\{([A-Z_]+)\}\}")
KNOWN = {"PROJECT", "TIMEZONE", "USER", "WORKSPACE", "BOT", "SLOT"}
CHECK_IN_KEYS = ("daily", "weekly", "monthly", "heartbeat", "interval", "time", "weekday", "month_day")


class BundleError(Exception):
    pass


def read_bundle(path: Path) -> tuple[str, dict, dict[str, bytes]]:
    """(key, manifest, files) after every safety check. Raises BundleError."""
    try:
        z = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as e:
        raise BundleError(f"not a zip: {e}")
    files: dict[str, bytes] = {}
    tops = set()
    total = 0
    for info in z.infolist():
        name = info.filename
        p = PurePosixPath(name)
        if p.is_absolute() or ".." in p.parts or "\\" in name or name.startswith("~"):
            raise BundleError(f"unsafe path in zip: {name}")
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise BundleError(f"symlink in zip: {name}")
        if info.is_dir():
            continue
        total += info.file_size
        if total > 20 * 1024 * 1024:
            raise BundleError("bundle is over 20 MB unpacked")
        tops.add(p.parts[0])
        files["/".join(p.parts[1:])] = z.read(info)
    if len(tops) != 1:
        raise BundleError(f"a bundle holds one bot folder, found {sorted(tops)}")
    key = tops.pop()
    raw = files.pop("kirobot.json", None)
    if raw is None:
        raise BundleError("kirobot.json missing")
    try:
        m = json.loads(raw)
    except ValueError as e:
        raise BundleError(f"kirobot.json is not JSON: {e}")
    if m.get("format") != "kirobot" or m.get("format_version") != 1 or m.get("key") != key:
        raise BundleError("not a format-1 kirobot bundle for this folder")
    sums = (m.get("packed") or {}).get("sha256") or {}
    if set(sums) != set(files):
        raise BundleError(f"file list does not match the packed checksums ({len(sums)} vs {len(files)})")
    for rel, data in files.items():
        if hashlib.sha256(data).hexdigest() != sums[rel]:
            raise BundleError(f"checksum mismatch: {rel}")
    return key, m, files


def fill(text: str, values: dict[str, str]) -> str:
    return PLACEHOLDER.sub(lambda mt: values.get(mt.group(1), mt.group(0)), text)


def parse_sets(pairs) -> dict[str, str]:
    out = {}
    for kv in pairs or []:
        k, _, v = kv.partition("=")
        if k not in KNOWN:
            raise SystemExit(f"--set {k}: not a placeholder ({', '.join(sorted(KNOWN))})")
        out[k] = v
    return out


def cron_args(m: dict, job: dict, files: dict[str, bytes], values: dict[str, str], crons_dir: str, member: str) -> dict:
    args = {"name": f"{m['key']}-{job['name']}" if not job["name"].startswith(m["key"]) else job["name"],
            "cron_expr": job["cron_expr"], "timezone": fill(job.get("timezone", ""), values)}
    for k in ("minimal_context", "persistent_session", "hide_in_chat", "silent", "strict_schedule", "timeout", "timeout_secs"):
        if k in job and not (job["kind"] == "script" and k in ("hide_in_chat", "silent")):
            args[k] = job[k]
    if job["kind"] == "script":
        args["script"] = f"{crons_dir.rstrip('/')}/{script_name(m, job)}:{job.get('function', 'run')}"
        args["message"] = fill(job.get("message", ""), values)
    else:
        args["message"] = fill(files[job["file"]].decode("utf-8"), values)
    if job.get("member_bound") and member:
        args["member_id"] = member
    return args


def script_name(m: dict, job: dict) -> str:
    return f"kirobot_{m['key'].replace('-', '_')}_{Path(job['file']).name}"


def unfilled(text: str, values: dict[str, str]) -> list[str]:
    return sorted({p for p in PLACEHOLDER.findall(text) if p not in values})


def print_plan(key: str, m: dict, files: dict[str, bytes], values: dict[str, str], stage: str) -> None:
    name = m["name"]
    member = values.get("BOT", "<new bot key>")
    print(f"KIROBOT PLAN: {name} {m.get('version', '')} ({key})")
    print(f"Staging: {stage}")
    print("Raise these one at a time, each on a dashboard turn the user sent. Nothing is created without the user's OK.")
    n = 0

    def card(kind: str, params) -> None:
        nonlocal n
        n += 1
        print(f"{n}. CARD {kind} {json.dumps(params, ensure_ascii=False)}")

    card("crewmate.create", {"name": name, "goal": m["goal"]})
    fields = {"description": m["description"]}
    if m.get("model"):
        fields["model"] = m["model"]
    card("crewmate.update", {"name": member, "fields": fields})
    n += 1
    print(f"{n}. NOTES after create: run `install.py place {stage} --workspace <new bot workspace>` (on OK), then the user "
          "sends the new bot: \"First run: read kirobot/briefing.md and save it whole as your notes with save_notes, "
          "then start SETUP step 1.\" (a bot's notes can only be written by that bot)")
    ci = {k: m["check_ins"][k] for k in CHECK_IN_KEYS if k in m.get("check_ins", {})}
    card("crewmate.check_ins", {"member": member, **ci})
    caps = m.get("capabilities") or {}
    if any(caps.get(k) for k in ("needs_servers", "deny_servers", "auto_approve_reads")):
        n += 1
        print(f"{n}. CAPABILITIES in the new bot's own chat (request_capabilities, the user presses each card): "
              f"needs {caps.get('needs_servers') or 'nothing extra'}; auto-approve reads {caps.get('auto_approve_reads') or []}; "
              f"never use {caps.get('deny_servers') or []}" + (" (@company-internal = every company-internal server; list them with the user)"
                                                                if "@company-internal" in (caps.get("deny_servers") or []) else ""))
    if m.get("skills"):
        n += 1
        print(f"{n}. SKILLS (each only on OK; `place --skills`): {', '.join(m['skills'])} -> <new bot workspace>/skills/")
        for need in m.get("skill_needs", []):
            print(f"   note: {need}")
    for job in m.get("jobs", []):
        n += 1
        args = cron_args(m, job, files, values, "~/.kiro/crew/crons", member)
        missing = unfilled(json.dumps(args), values)
        where = "copy the script with `install.py job`, then cron_add" if job["kind"] == "script" else "cron_add"
        print(f"{n}. OFFER JOB {job['name']} ({job['kind']}, {job['cron_expr']}): {job.get('about', '')}")
        print(f"   on OK: {where} " + json.dumps({k: (v if k != 'message' or len(v) < 160 else v[:157] + '...') for k, v in args.items()}, ensure_ascii=False))
        if missing:
            print(f"   fill first: {', '.join('{{' + p + '}}' for p in missing)}")
        if job["kind"] == "script" and not job.get("member_bound"):
            print("   no member_id: a bot-bound script job may not message a session")
    print(f"Cards: {n} steps. Then tell the user what is installed and what was skipped.")


def cmd_plan(a) -> int:
    values = parse_sets(a.set)
    try:
        key, m, files = read_bundle(Path(a.bundle))
    except BundleError as e:
        print(f"REFUSED: {e}")
        return 1
    stage = Path(a.stage or os.path.join(os.environ.get("KIROCREW_SCRATCH") or os.path.expanduser("~/.kiro/crew/kirobot-staging"), key))
    if a.dry_run:
        print("[dry run: nothing written]")
    else:
        if stage.exists():
            shutil.rmtree(stage)
        for rel, data in files.items():
            (stage / rel).parent.mkdir(parents=True, exist_ok=True)
            (stage / rel).write_bytes(data)
        (stage / "kirobot.json").write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"unpacked {len(files) + 1} files to {stage}")
    print_plan(key, m, files, values, str(stage))
    return 0


def load_stage(stage: Path) -> tuple[dict, dict[str, bytes]]:
    m = json.loads((stage / "kirobot.json").read_text(encoding="utf-8"))
    files = {}
    for rel, digest in (m.get("packed") or {}).get("sha256", {}).items():
        data = (stage / rel).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"staged file changed since unpack: {rel}")
        files[rel] = data
    return m, files


def cmd_place(a) -> int:
    m, files = load_stage(Path(a.stage))
    ws = Path(os.path.expanduser(a.workspace))
    values = {"WORKSPACE": str(ws), **parse_sets(a.set)}
    picked = set()
    if a.skills:
        names = sorted({rel.split("/")[1] for rel in files if rel.startswith("skills/")})
        picked = set(names) if a.skills == "all" else {s.strip() for s in a.skills.split(",")}
        unknown = picked - set(names)
        if unknown:
            raise SystemExit(f"not in this bundle: {', '.join(sorted(unknown))}")
    for rel, data in sorted(files.items()):
        if rel.startswith("skills/"):
            name = rel.split("/")[1]
            if name not in picked:
                continue
            dest = ws / rel
        else:
            dest = ws / "kirobot" / rel
        if rel.endswith((".md", ".json", ".html", ".txt", ".lean", ".toml", ".py")) and not rel.startswith("skills/"):
            data = fill(data.decode("utf-8"), values).encode("utf-8")
        print(("would write " if a.dry_run else "write ") + str(dest))
        if not a.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists() and dest.read_bytes() != data and rel.startswith("skills/"):
                raise SystemExit(f"refused: {dest} exists and differs; back it up or use tools/skills.py update")
            dest.write_bytes(data)
    kit = ws / "kirobot" / "kirobot.json"
    print(("would write " if a.dry_run else "write ") + str(kit))
    if not a.dry_run:
        kit.parent.mkdir(parents=True, exist_ok=True)
        kit.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


def cmd_job(a) -> int:
    m, files = load_stage(Path(a.stage))
    job = next((j for j in m.get("jobs", []) if j["name"] == a.job), None)
    if job is None:
        raise SystemExit(f"no job {a.job!r}; jobs: {', '.join(j['name'] for j in m.get('jobs', []))}")
    values = {"WORKSPACE": os.path.expanduser(a.workspace), **parse_sets(a.set)}
    if a.slot:
        values["SLOT"] = a.slot
    crons = a.crons_dir or "~/.kiro/crew/crons"
    args = cron_args(m, job, files, values, crons, a.member or "")
    left = unfilled(json.dumps(args), values)
    if left:
        raise SystemExit(f"fill first: {', '.join('{{' + p + '}}' for p in left)} (--set K=V, --slot)")
    if job["kind"] == "script":
        dest = Path(os.path.expanduser(crons)) / script_name(m, job)
        print(("would write " if a.dry_run else "write ") + str(dest))
        if not a.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(fill(files[job["file"]].decode("utf-8"), values), encoding="utf-8")
        print(f"preview: kirocrew cron preview {args['script']} -m 'dry=1'")
    print("cron_add " + json.dumps(args, ensure_ascii=False))
    return 0


def cmd_where(a) -> int:
    home = Path(os.path.expanduser(a.home or "~"))
    cfg = json.loads((home / ".kiro" / "crew" / "config.json").read_text(encoding="utf-8"))
    agent = (cfg.get("agents") or {}).get(a.key)
    if not agent:
        raise SystemExit(f"no bot {a.key!r}")
    ws_name = agent.get("workspace") or "default"
    entry = (cfg.get("workspaces") or {}).get(ws_name) or {}
    ws_dir = entry.get("dir") or entry.get("path") or f"workspace-{ws_name}"
    ws = Path(ws_dir) if os.path.isabs(ws_dir) else home / ".kiro" / "crew" / ws_dir
    store = agent.get("memory_store") or ""
    print(json.dumps({"bot": a.key, "workspace": str(ws), "slot": f"member-{a.key}.memory-{store}" if store else ""}))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("bundle"); p.add_argument("--dry-run", action="store_true")
    p.add_argument("--stage"); p.add_argument("--set", action="append")
    p = sub.add_parser("place"); p.add_argument("stage"); p.add_argument("--workspace", required=True)
    p.add_argument("--skills"); p.add_argument("--set", action="append"); p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("job"); p.add_argument("stage"); p.add_argument("job"); p.add_argument("--workspace", required=True)
    p.add_argument("--slot"); p.add_argument("--member"); p.add_argument("--crons-dir"); p.add_argument("--set", action="append")
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("where"); p.add_argument("key"); p.add_argument("--home")
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] not in ("plan", "place", "job", "where", "-h", "--help"):
        argv.insert(0, "plan")  # `install.py --dry-run x.kirobot` is the plan
    a = ap.parse_args(argv)
    return {"plan": cmd_plan, "place": cmd_place, "job": cmd_job, "where": cmd_where}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())

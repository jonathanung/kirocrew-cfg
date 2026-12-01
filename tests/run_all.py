#!/usr/bin/env python3
"""Every test for the kirobots package, one command:

    python3 tests/run_all.py            # all tests
    python3 tests/run_all.py pack grep  # only tests whose name holds one of these words

Writes only under a scratch folder ($KIROCREW_SCRATCH, else a temp dir), never
in ~/.kiro: skills.py runs against a fake home, cron preview against a throwaway
KIROCREW_HOME, and the package itself is copied before any test edits it.
Exit 0 when every test passes.
"""
from __future__ import annotations

import getpass
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
BASE = Path(os.environ.get("KIROCREW_SCRATCH") or tempfile.gettempdir()) / "kirobots-tests"
HOME = Path(os.path.expanduser("~"))
ALL = sorted(d.name for d in (ROOT / "bots").iterdir() if d.is_dir())
sys.path.insert(0, str(ROOT / "tools"))
import pack  # noqa: E402
import snapshot  # noqa: E402


def run(cmd, cwd=None, env=None, timeout=600):
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout + p.stderr)


def fresh(name: str) -> Path:
    d = BASE / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def say(*parts):
    text = " ".join(str(x) for x in parts)
    print("    " + text.replace(str(BASE), "<scratch>").replace(str(HOME), "~"))


class Ctx:
    """The parts of the gateway's ScriptContext the jobs use."""

    def __init__(self, message):
        self.message = message
        self.notes, self.sent = [], []

    def notify(self, text, **kw):
        self.notes.append(text)
        return {}

    def send_to_session(self, slot, message):
        self.sent.append((slot, message))
        return {"ok": True, "slot": slot}


def load(path: Path):
    spec = importlib.util.spec_from_file_location(f"job_{path.stem}_{time.time_ns()}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def outcome(mod, msg):
    ctx = Ctx(msg)
    try:
        mod.run(ctx)
        return "returned", ctx
    except Exception as e:
        return type(e).__name__ + (f": {str(e)[:120]}" if str(e) else ""), ctx


def built(out: Path) -> dict[str, Path]:
    code, text = run([PY, str(ROOT / "tools" / "pack.py"), "--all", "--out", str(out)])
    assert code == 0, text
    return {k: out / f"{k}.kirobot" for k in ALL}


def unzip(bundle: Path, dest: Path) -> Path:
    with zipfile.ZipFile(bundle) as z:
        z.extractall(dest)
    return dest / bundle.stem


def git(repo, *args, env_extra=None):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid", **(env_extra or {}))
    code, out = run(["git", "-C", str(repo), *args], env=env)
    assert code == 0, out
    return out


def make_repo(root: Path) -> tuple[Path, Path]:
    """A repo with an old unpushed branch, a branch with no upstream and old dirty files."""
    remote = root / "remote.git"
    run(["git", "init", "-q", "--bare", "-b", "main", str(remote)])
    repo = root / "repo"
    run(["git", "init", "-q", "-b", "main", str(repo)])
    (repo / "README.md").write_text("# Demo\n\n## Setup\n1. a\n2. b\n\n```\n$ make\n```\n")
    git(repo, "add", "README.md")
    git(repo, "commit", "-q", "-m", "init")
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "-q", "-u", "origin", "main")
    old = {"GIT_COMMITTER_DATE": "2026-01-05T10:00:00Z", "GIT_AUTHOR_DATE": "2026-01-05T10:00:00Z"}
    git(repo, "checkout", "-q", "-b", "tracked")
    git(repo, "push", "-q", "-u", "origin", "tracked")
    (repo / "a.txt").write_text("a\n")
    git(repo, "add", "a.txt")
    git(repo, "commit", "-q", "-m", "fix flaky test", env_extra=old)
    git(repo, "checkout", "-q", "-b", "lonely")
    (repo / "b.txt").write_text("b\n")
    git(repo, "add", "b.txt")
    git(repo, "commit", "-q", "-m", "wip", env_extra=old)
    (repo / "dirty.txt").write_text("x\n")
    old_t = time.time() - 3 * 86400
    os.utime(repo / "dirty.txt", (old_t, old_t))
    return repo, remote


# ---------------------------------------------------------------- tests

def test_pack_check_all():
    code, out = run([PY, str(ROOT / "tools" / "pack.py"), "--check", "--all"])
    print(out.rstrip())
    assert code == 0, "pack --check failed"
    for k in ALL:
        assert f"OK {k}:" in out, k


def test_script_jobs_fake_ctx():
    work = fresh("jobs")
    dist = built(work / "dist")
    repo, remote = make_repo(work)
    for key in ALL:
        m = json.loads((ROOT / "bots" / key / "kirobot.json").read_text())
        jobs = [j for j in m.get("jobs", []) if j["kind"] == "script"]
        if not jobs:
            continue
        b = unzip(dist[key], work / "x")
        for j in jobs:
            ws = work / "ws" / key / j["name"]
            (ws / "project").mkdir(parents=True)
            (ws / "project" / "config.json").write_text(json.dumps({"repos": [str(repo)], "gh": False}))
            mod = load(b / j["file"])
            r1, c1 = outcome(mod, "dry=1")
            r2, c2 = outcome(mod, json.dumps({"workspace": str(ws), "dry": 1}))
            wrote_dry = [p for p in ws.rglob("*") if p.is_file() and "project" not in p.parts]
            say(f"{key}/{j['name']}: dry=1 -> {r1}; dry with workspace -> {r2}; files written in dry runs: {len(wrote_dry)}")
            assert r1.startswith("Skip") and r2.startswith("Skip") and not wrote_dry, (r1, r2)
            if j["name"] == "fv-hourly-round":
                continue  # its real runs are below
            r3, c3 = outcome(mod, json.dumps({"workspace": str(ws)}))
            r4, c4 = outcome(mod, json.dumps({"workspace": str(ws)}))
            files = sorted(p.relative_to(ws).as_posix() for p in ws.rglob("*") if p.is_file())
            say(f"   real run 1 -> {r3.splitlines()[0][:90]}; run 2 -> {r4.splitlines()[0][:90]}; files: {files}")
            assert r3.split(":")[0] in ("Report", "Skip") and r4.split(":")[0] in ("Report", "Skip"), (r3, r4)
    # Supernova's digest finds the planted asks, and reports only on change.
    b = work / "x" / "supernova"
    ws = work / "ws-digest"
    (ws / "project").mkdir(parents=True)
    (ws / "project" / "config.json").write_text(json.dumps({"repos": [str(repo)], "gh": False}))
    mod = load(b / "jobs" / "action_digest.py")
    r1, _ = outcome(mod, json.dumps({"workspace": str(ws)}))
    r2, _ = outcome(mod, json.dumps({"workspace": str(ws)}))
    items = json.loads((ws / "signals" / "action-items.json").read_text())["items"]
    rules = sorted({i["rule"] for i in items})
    say(f"action-digest rules found: {rules}; run 1 {r1.split(':')[0]}, run 2 (no change) {r2.split(':')[0]}")
    assert {"A8", "A9", "A10"} <= set(rules) and r1.startswith("Report") and r2.startswith("Skip")
    # The Skill Foundry digest reads a fake sessions folder.
    sess = work / "sessions"
    sess.mkdir()
    now = time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime())
    rows = [{"title": "demo"}, dict(role="assistant", content="done", ts=now),
            dict(role="user", content="no, I said only the README", ts=now),
            dict(role="user", content="[sent by session x] automation", ts=now),
            dict(role="user", content="thanks", ts=now)]
    (sess / "dashboard_demo.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    wsf = work / "ws-foundry"
    mod = load(work / "x" / "skill-foundry" / "jobs" / "chat_digest.py")
    r, _ = outcome(mod, json.dumps({"workspace": str(wsf), "sessions_dir": str(sess), "lookback_hours": 1}))
    dig = json.loads((wsf / "signals" / "chats-latest.json").read_text())
    say(f"chat-digest -> {r}; items: {[i['quote'] for i in dig['items']]}")
    assert r.startswith("Skip") and [i["quote"] for i in dig["items"]] == ["no, I said only the README"]
    # Formal Verifier gate: work hours, login down alerts once, recovery, hand-off.
    mod = load(work / "x" / "formal-verifier" / "jobs" / "fv_round.py")
    wsv = work / "ws-fv"
    (wsv / "kirobot" / "jobs").mkdir(parents=True)
    (wsv / "kirobot" / "jobs" / "hourly-round.md").write_text("round text")
    allday = {"work_days": "0-6", "work_hours": "0-24"}
    r0, c0 = outcome(mod, json.dumps({"workspace": str(wsv), "slot": "s1", "work_days": "0-0", "work_hours": "0-0"}))
    bad = dict(allday, workspace=str(wsv), slot="s1", remote=str(work / "no-such-remote.git"))
    r1, c1 = outcome(mod, json.dumps(bad))
    r2, c2 = outcome(mod, json.dumps(bad))
    good = dict(allday, workspace=str(wsv), slot="s1", remote=str(remote))
    r3, c3 = outcome(mod, json.dumps(good))
    r4, c4 = outcome(mod, json.dumps(good))
    say(f"fv-round outside hours -> {r0.split(':')[0]}; login down -> {r1.split(':')[0]} then {r2.split(':')[0]}; "
        f"login back -> {r3.split(':')[0]} (sent {len(c3.sent)}), next -> {r4.split(':')[0]} (sent {len(c4.sent)})")
    assert r0.startswith("Skip") and not c0.sent
    assert r1.startswith("Report") and r2.startswith("Skip") and not c1.sent and not c2.sent
    assert r3.startswith("Report") and len(c3.sent) == 1 and c3.sent[0] == ("s1", "[Hourly round] round text")
    assert r4.startswith("Skip") and len(c4.sent) == 1


def test_cron_preview_real():
    """The real `kirocrew cron preview`, pointed at a throwaway data home.

    Preview only runs scripts under <data home>/crons/, and this work may not
    write the real ~/.kiro/crew/crons/. KIROCREW_HOME moves the data home to a
    scratch folder, so the real preview code runs and the real one is untouched.
    """
    if shutil.which("kirocrew") is None:
        say("SKIPPED: kirocrew is not on PATH; the fake-ctx test covers the scripts")
        return
    work = fresh("preview")
    dist = built(work / "dist")
    home = work / "home"
    (home / "crons").mkdir(parents=True)
    cfg = HOME / ".kiro" / "crew" / "config.json"
    before = hashlib.sha256(cfg.read_bytes()).hexdigest() if cfg.exists() else None
    env = dict(os.environ, KIROCREW_HOME=str(home))
    for key in ALL:
        m = json.loads((ROOT / "bots" / key / "kirobot.json").read_text())
        b = unzip(dist[key], work / "x")
        for j in (j for j in m.get("jobs", []) if j["kind"] == "script"):
            dest = home / "crons" / f"kirobot_{key.replace('-', '_')}_{Path(j['file']).name}"
            shutil.copy(b / j["file"], dest)
            code, out = run(["kirocrew", "cron", "preview", f"{dest}:{j.get('function', 'run')}", "-m", "dry=1"],
                            cwd=work, env=env, timeout=120)
            lines = [l for l in out.splitlines() if l.strip() and " WARNING " not in l and "retired" not in l]
            say(f"{key}/{j['name']}: exit={code} | " + " | ".join(lines[-3:])[:220])
            assert code == 0 and ("Skip" in out or "Completed" in out), out[-400:]
    after = hashlib.sha256(cfg.read_bytes()).hexdigest() if cfg.exists() else None
    say("real config.json unchanged:", before == after)
    assert before == after


def test_install_dry_run_cards():
    work = fresh("install")
    dist = built(work / "dist")
    inst = ROOT / "skills" / "kirobot" / "install.py"
    for key in ALL:
        m = json.loads((ROOT / "bots" / key / "kirobot.json").read_text())
        stage = work / "stage" / key
        code, out = run([PY, str(inst), "--dry-run", str(dist[key]), "--stage", str(stage)])
        steps = re.findall(r"^\d+\. (CARD \S+|NOTES|CAPABILITIES|SKILLS|OFFER JOB \S+)", out, re.M)
        want = ["CARD crewmate.create", "CARD crewmate.update", "NOTES", "CARD crewmate.check_ins"]
        caps = m.get("capabilities") or {}
        if any(caps.get(k) for k in ("needs_servers", "deny_servers", "auto_approve_reads")):
            want.append("CAPABILITIES")
        if m.get("skills"):
            want.append("SKILLS")
        want += [f"OFFER JOB {j['name']}" for j in m.get("jobs", [])]
        say(f"{key}: {steps}")
        assert code == 0 and steps == want, (steps, want)
        assert not stage.exists(), "dry run wrote the staging folder"
    # A real plan, place and job into scratch: placeholders get filled.
    stage = work / "stage" / "supernova"
    code, out = run([PY, str(inst), "plan", str(dist["supernova"]), "--stage", str(stage), "--set", "TIMEZONE=Europe/Paris"])
    assert code == 0 and (stage / "kirobot.json").is_file(), out
    ws = work / "ws"
    code, out = run([PY, str(inst), "place", str(stage), "--workspace", str(ws)])
    assert code == 0 and (ws / "kirobot" / "briefing.md").is_file(), out
    code, out = run([PY, str(inst), "job", str(stage), "action-digest", "--workspace", str(ws),
                     "--crons-dir", str(work / "crons"), "--set", "TIMEZONE=Europe/Paris"])
    args = json.loads(out.split("cron_add ", 1)[1])
    say(f"job args: script={args['script']} timezone={args['timezone']} message={args['message']}")
    assert code == 0 and args["timezone"] == "Europe/Paris" and str(ws) in args["message"] and "{{" not in out
    assert (work / "crons" / "kirobot_supernova_action_digest.py").is_file()
    code, out = run([PY, str(inst), "job", str(stage), "action-digest", "--workspace", str(ws), "--dry-run",
                     "--crons-dir", str(work / "crons2")])
    say("job without TIMEZONE ->", out.strip().splitlines()[-1])
    assert code != 0 and "fill first" in out and not (work / "crons2").exists()
    # Tampered and unsafe bundles are refused.
    raw = zipfile.ZipFile(dist["supernova"])
    t = work / "tampered.kirobot"
    with zipfile.ZipFile(t, "w") as z:
        for info in raw.infolist():
            data = raw.read(info)
            z.writestr(info, data + b"\nextra" if info.filename.endswith("RULES.md") else data)
    code, out = run([PY, str(inst), "--dry-run", str(t)])
    say("tampered ->", out.strip())
    assert code == 1 and "checksum mismatch" in out
    u = work / "unsafe.kirobot"
    with zipfile.ZipFile(u, "w") as z:
        z.writestr("supernova/../../evil.txt", "x")
    code, out = run([PY, str(inst), "--dry-run", str(u)])
    say("zip-slip ->", out.strip())
    assert code == 1 and "unsafe path" in out


def test_dashboard_fields_match():
    for key in ALL:
        d = ROOT / "bots" / key / "dashboard"
        m = json.loads((ROOT / "bots" / key / "kirobot.json").read_text())
        model = (ROOT / "common" / m["common"]["dashboard/model.json"]) if "dashboard/model.json" in m.get("common", {}) else d / "model.json"
        view = (ROOT / "common" / m["common"]["dashboard/view.html"]) if "dashboard/view.html" in m.get("common", {}) else d / "view.html"
        declared = set(json.loads(model.read_text())["types"])
        html = view.read_text()
        read = set(re.findall(r"""(?:\bsub|\.subscribe)\(\s*['"]([A-Za-z0-9_.]+)['"]""", html))
        say(f"{key:17} model {len(declared)} fields, view reads {len(read)}; only in model: {sorted(declared - read)}; only in view: {sorted(read - declared)}")
        assert declared == read, key
        assert "innerHTML" not in html, f"{key}: recorded text must not go through innerHTML"


def test_lean_examples_planted_bugs():
    lake = shutil.which("lake") or (HOME / ".elan" / "bin" / "lake")
    if not Path(lake).exists():
        say("SKIPPED: lake is not installed (playbooks/lean-setup.md); the bundle still ships the examples")
        return
    code, out = run([PY, str(ROOT / "bots" / "formal-verifier" / "tools" / "planted_bug.py"),
                     str(ROOT / "bots" / "formal-verifier" / "examples")], timeout=1200)
    for l in out.strip().splitlines():
        say(l)
    assert code == 0 and "PLANTED-BUG CHECK: PASS" in out
    assert not (ROOT / "bots" / "formal-verifier" / "examples" / ".lake").exists(), "the check built in the source folder"


def test_pack_refuses_planted_secrets():
    work = fresh("negative")
    deny = work / "denylist.json"
    deny.write_text(json.dumps({"terms": ["zorblax-internal"], "patterns": [r"\bTKT-\d{5}\b"]}))
    cases = {
        "AWS access key id": ("RULES.md", "\naws key: " + "AKIA" + "IOSFODNN7EXAMPLE" + "\n", None),
        "private key": ("RULES.md", "\n-----BEGIN " + "RSA PRIVATE KEY-----\nabc\n", None),
        "credential path": ("RULES.md", "\nread ~/." + "aws/credentials\n", None),
        "absolute home path": ("RULES.md", "\nsee " + str(HOME) + "/notes.txt\n", None),
        "email address": ("RULES.md", "\nmail pat" + "@" + "mailhost.net\n", None),
        "personal name": ("RULES.md", "\nask " + getpass.getuser() + "\n", None),
        "denylisted term": ("RULES.md", "\nrun the zorblax-internal build\n", deny),
        "denylisted pattern": ("RULES.md", "\nsee TKT-" + "12345\n", deny),
        "memory or chat file": ("sessions.jsonl", '{"role": "user", "content": "hi"}\n', None),
    }
    for label, (rel, text, denylist) in cases.items():
        bot = work / label.replace(" ", "-") / "supernova"
        shutil.copytree(ROOT / "bots" / "supernova", bot)
        p = bot / rel
        p.write_text((p.read_text() if p.exists() else "") + text)
        m = json.loads((bot / "kirobot.json").read_text())
        if rel not in m["files"]:
            m["files"].append(rel)
            (bot / "kirobot.json").write_text(json.dumps(m))
        env = dict(os.environ, KIROBOT_DENYLIST=str(denylist)) if denylist else None
        code, out = run([PY, str(ROOT / "tools" / "pack.py"), "--check", "--bot-dir", str(bot), "--out", str(work / "dist")], env=env)
        hit = [l for l in out.splitlines() if label in l or (label == "memory or chat file" and "memory or chat" in l)]
        say(f"{label:24} exit={code} {'REFUSED' if 'REFUSED' in out else 'packed?!'} | {hit[0].strip() if hit else out[:120]}")
        assert code == 1 and "REFUSED" in out and hit, label
        assert not (work / "dist").exists(), "a refused bundle was written"
    clean = work / "clean" / "supernova"
    shutil.copytree(ROOT / "bots" / "supernova", clean)
    code, out = run([PY, str(ROOT / "tools" / "pack.py"), "--check", "--bot-dir", str(clean)],
                    env=dict(os.environ, KIROBOT_DENYLIST=str(deny)))
    say(f"clean copy with the same denylist -> exit={code}")
    assert code == 0, out
    code, out = run([PY, str(ROOT / "tools" / "pack.py"), "--check", "--bot-dir", str(clean)],
                    env=dict(os.environ, KIROBOT_DENYLIST=str(work / "no-such-denylist.json")))
    say("a named denylist that is missing ->", out.strip().splitlines()[-1])
    assert code != 0 and "no such file" in out
    shutil.rmtree(work)
    say("copies removed:", not work.exists())


def test_grep_bundles_names_and_denylist():
    """An independent grep of every packed bundle for this machine's names and the local denylist."""
    work = fresh("grep")
    dist = built(work / "dist")
    ci, cs = pack.personal_names()
    deny = pack.local_denylist()
    say(f"names checked: {len(ci | cs)} (login, account name, git name, local denylist); "
        f"local denylist entries: {sum(len(v) for k, v in deny.items() if k != 'names')}")

    def grep(where, flags, words):
        words = [w for w in words if w]
        if not words:
            return []
        args = ["grep", "-rnoF" + flags]
        for w in words:
            args += ["-e", w]
        p = subprocess.run(args + [str(where)], capture_output=True, text=True)
        return [l for l in p.stdout.splitlines() if l]
    for key in ALL:
        b = unzip(dist[key], work / "x")
        hits = (grep(b, "w", cs) + grep(b, "iw", ci) + grep(b, "iw", deny.get("terms", []))
                + grep(b, "w", deny.get("terms_case_sensitive", [])) + grep(b, "i", deny.get("substrings", [])))
        say(f"{key:17} {sum(1 for f in b.rglob('*') if f.is_file()):3} files, "
            f"{len(list((b / 'skills').glob('*')))} skills shipped, hits: {len(hits)}")
        assert not hits, hits[:5]


def test_skill_copies_match_manifest():
    man = json.loads((ROOT / "skills" / "manifest.json").read_text())
    versions = (ROOT / "VERSIONS.md").read_text()
    deps = (ROOT / "skills" / "DEPENDENCIES.md").read_text()
    on_disk = {d.name for g in snapshot.GROUPS for d in (ROOT / "skills" / g).iterdir() if (d / "SKILL.md").is_file()}
    assert set(man["skills"]) == on_disk, (sorted(on_disk - set(man["skills"])), sorted(set(man["skills"]) - on_disk))
    nfiles = 0
    for name, e in man["skills"].items():
        folder = ROOT / "skills" / e["group"] / name
        got = {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in snapshot.files_of(folder)}
        assert got == e["files"], f"{name}: files differ from skills/manifest.json (run tools/snapshot.py after an edit)"
        assert e["skill_md_sha256"] == got["SKILL.md"] and e["skill_md_sha256"] in versions, f"VERSIONS.md lacks {name}"
        assert f"| {name} |" in deps, f"DEPENDENCIES.md lacks {name}"
        nfiles += len(got)
    say(f"{len(man['skills'])} skills, {nfiles} files: every sha256 matches manifest.json; "
        "VERSIONS.md and DEPENDENCIES.md list each")
    home = fresh("snapshot-home")
    for name, e in man["skills"].items():
        shutil.copytree(ROOT / "skills" / e["group"] / name, home / ".kiro" / "crew" / "skills" / name)
    code, out = run([PY, str(ROOT / "tools" / "snapshot.py"), "--check", "--home", str(home)])
    say("snapshot --check against a fake install of every skill:", out.strip())
    assert code == 0


def test_tracked_files_generic_scan():
    """Every file git tracks (or would track: not ignored) passes the generic checks pack.py uses."""
    p = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                       capture_output=True, text=True)
    if p.returncode != 0:
        say("SKIPPED: not a git checkout")
        return
    rels = sorted({r for r in p.stdout.split("\0") if r and (ROOT / r).is_file()})
    probs = pack.Problems()
    pack.scan_files({r: (ROOT / r).read_bytes() for r in rels}, probs, placeholders=False)
    say(f"{len(rels)} files scanned for credentials, credential paths, chat rows, memory files, home paths, emails, "
        f"personal names and local denylist terms: {len(probs)} problem(s)")
    assert not probs, probs[:10]


def test_third_party_notices():
    """Every copied skill is named in THIRD_PARTY_NOTICES.md, and each MIT text there matches LICENSES/."""
    spec = importlib.util.spec_from_file_location("check_upstream", ROOT / "tools" / "check_upstream.py")
    cu = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cu)
    notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
    missing = [s for s in cu.SKILLS if not (ROOT / "skills" / "deps" / s / "SKILL.md").is_file()]
    assert not missing, f"listed skills not shipped: {missing}"
    unnamed = [s for s in cu.SKILLS if not re.search(rf"(?<![\w-]){re.escape(s)}(?![\w-])", notices)]
    assert not unnamed, f"skills missing from THIRD_PARTY_NOTICES.md: {unnamed}"
    for fname in cu.LICENSES:
        text = (ROOT / "LICENSES" / fname).read_text(encoding="utf-8").strip()
        assert text.startswith("MIT License"), fname
        assert text in notices, f"{fname} text not reproduced in THIRD_PARTY_NOTICES.md"
    say(f"{len(cu.SKILLS)} copied skills named; {len(cu.LICENSES)} MIT texts match LICENSES/")

def test_skills_py_fake_home():
    work = fresh("skills")
    pkg = work / "pkg"
    shutil.copytree(ROOT, pkg, ignore=shutil.ignore_patterns("dist", ".git", "__pycache__", "OSS-REPORT.md", "denylist.local.json"))
    home = work / "home"
    crew, kiro = home / ".kiro" / "crew" / "skills", home / ".kiro" / "skills"
    man = json.loads((pkg / "skills" / "manifest.json").read_text())["skills"]
    names = sorted(list(man) + ["kirobot"])
    project = sorted(n for n, e in man.items() if e.get("project_specific"))
    tool = [PY, str(pkg / "tools" / "skills.py"), "--home", str(home)]

    def sk(*args):
        return run(tool + list(args))

    def short(out):
        return " | ".join(l.strip() for l in out.strip().splitlines() if not l.startswith("Note:"))[:300]

    # A fresh, empty skills dir under the scratch folder.
    code, out = sk("status")
    new = re.findall(r"^(\S+)\s+new\s", out, re.M)
    say(f"status on an empty fake home: exit={code}; {len(new)} of {len(names)} skills are 'new'")
    assert code == 0 and sorted(new) == names, out[-600:]
    code, out = sk("install", "--all", "--dry-run")
    planned = re.findall(r"^install (\S+) -> ", out, re.M)
    say(f"install --all --dry-run: exit={code}; {len(planned)} skills, {len(re.findall('would write', out))} files listed; "
        f"left out (install only when named): {project}; anything written: {home.exists()}")
    assert code == 0 and sorted(planned) == sorted(set(names) - set(project)) and not home.exists()
    # Some skills already installed: one in each skill root, one of them managed.
    for name, base in (("warden-core", crew), ("unslop", kiro), ("code-reviews", kiro)):
        shutil.copytree(ROOT / "skills" / man[name]["group"] / name, base / name)
    (kiro / "code-reviews" / ".kirocrew-managed").write_text("")
    code, out = sk("status", "warden-core", "warden-dev", "unslop", "code-reviews", "kirobot")
    say("status:\n      " + out.strip().replace("\n", "\n      ").replace(str(home), "<fake home>"))
    assert re.search(r"warden-dev\s+new", out) and re.search(r"warden-core\s+same", out) and "[managed]" in out
    code, out = sk("install", "warden-dev", "kirobot", "--dry-run")
    assert code == 0 and "would write" in out and not (crew / "warden-dev").exists()
    say("install --dry-run:", len(re.findall("would write", out)), "files listed, none written")
    code, out = sk("install", "warden-dev", "warden-core", "kirobot")
    say("install:", short(out).replace(str(home), "<fake home>"))
    assert (crew / "warden-dev" / "SKILL.md").is_file() and (crew / "kirobot" / "install.py").is_file()
    assert "skip warden-core: same" in out and "restart" in out
    # update with backup: the package moves ahead of the installed copy
    p = pkg / "skills" / "warden" / "warden-dev" / "SKILL.md"
    original = p.read_text()
    p.write_text(original + "\nA line the package added.\n")
    code, out = sk("status", "warden-dev")
    assert "package newer" in out, out
    code, out = sk("update", "warden-dev", "--dry-run")
    assert "would back up" in out and "added" not in (crew / "warden-dev" / "SKILL.md").read_text()
    code, out = sk("update", "warden-dev")
    backups = sorted((home / ".kiro" / "crew" / "skill-backups" / "warden-dev").iterdir())
    has_line = "package added" in (crew / "warden-dev" / "SKILL.md").read_text()
    say(f"update: exit={code}; backups: {len(backups)}; installed has the new line: {has_line}")
    assert code == 0 and len(backups) == 1 and has_line and (backups[0] / "SKILL.md").read_text() == original
    # refuse a managed skill; a forced update keeps the install's marker
    m = pkg / "skills" / "deps" / "code-reviews" / "SKILL.md"
    m.write_text(m.read_text() + "\npackage edit\n")
    code, out = sk("update", "code-reviews")
    say("update managed:", short(out))
    assert code == 1 and "REFUSED code-reviews: managed" in out
    code, out = sk("update", "code-reviews", "--force-managed")
    marker = (kiro / "code-reviews" / ".kirocrew-managed").exists()
    say(f"update managed --force-managed: exit {code}; marker kept: {marker}")
    assert code == 0 and "package edit" in (kiro / "code-reviews" / "SKILL.md").read_text() and marker
    # refuse a local edit
    u = kiro / "unslop" / "SKILL.md"
    u.write_text(u.read_text() + "\nA local edit the package lacks.\n")
    code, out = sk("update", "unslop")
    say("update with a local edit:", short(out))
    assert code == 1 and "installed copy changed locally" in out and "local edit" in out
    # rollback
    code, out = sk("rollback", "warden-dev")
    say("rollback:", short(out).replace(str(home), "<fake home>"))
    assert code == 0 and (crew / "warden-dev" / "SKILL.md").read_text() == original
    # pull: the local edit comes back into the package, and VERSIONS.md moves
    before = (pkg / "VERSIONS.md").read_text()
    code, out = sk("pull", "unslop", "--dry-run")
    assert "would write" in out and "local edit" not in (pkg / "skills" / "deps" / "unslop" / "SKILL.md").read_text()
    code, out = sk("pull", "unslop")
    new_sha = hashlib.sha256(u.read_bytes()).hexdigest()
    after = (pkg / "VERSIONS.md").read_text()
    pulled = "local edit" in (pkg / "skills" / "deps" / "unslop" / "SKILL.md").read_text()
    kept = after.count("| warden") == before.count("| warden")
    say(f"pull: exit={code}; package copy has the edit: {pulled}; VERSIONS.md lists the new sha256: {new_sha in after}; "
        f"other rows kept: {kept}")
    assert code == 0 and pulled and new_sha in after and new_sha not in before and kept
    code, out = sk("status", "unslop")
    assert re.search(r"unslop\s+same", out), out
    say("real ~/.kiro untouched: this test only ever passed --home", str(home).replace(str(BASE), "<scratch>"))


SKILL_PATH = re.compile(r"(?:~|\$HOME)/\.kiro/(?:crew/)?skills/([a-z0-9][a-z0-9-]*)((?:/[A-Za-z0-9_.-]+)*)")
LOCAL_REF = re.compile(r"(?<![\w/.~$-])((?:scripts|references|cases|evidence)/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_][A-Za-z0-9_.-]*\.[A-Za-z0-9]+)")
CODE_BLOCK = re.compile(r"^\s*(```|~~~).*?^\s*\1", re.S | re.M)
BOT_REF = re.compile(r"\bkirobot/([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*)")
ROOT_REF = re.compile(r"(?<![\w/.~-])((?:tools|tests|bots|common|skills)/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*\.(?:py|md|json|sh))")


def package_skills() -> dict[str, Path]:
    out = {d.name: d for g in snapshot.GROUPS for d in sorted((ROOT / "skills" / g).iterdir()) if (d / "SKILL.md").is_file()}
    out["kirobot"] = ROOT / "skills" / "kirobot"
    return out


def front_name(text: str) -> str | None:
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    n = re.search(r"^name:\s*(\S+)", m.group(1), re.M) if m else None
    return n.group(1).strip("\"'") if n else None


def test_references_resolve():
    """No dangling link: every skill, path and script a skill, playbook or tool names exists in the package."""
    skills = package_skills()
    external = set(json.loads((ROOT / "skills" / "manifest.json").read_text()).get("missing", {}))
    bad, counts = [], {"skill names": 0, "skill paths": 0, "local files": 0, "bot kit paths": 0, "package paths": 0}
    for name, folder in skills.items():
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        if front_name(text) != name:
            bad.append(f"{name}/SKILL.md: frontmatter name {front_name(text)!r} is not the folder name")
        for ref in snapshot.references(folder, skills):
            counts["skill names"] += 1
            if ref not in skills and ref not in external and ref not in snapshot.GROUPS:
                bad.append(f"{name}: names skill {ref!r}, neither in the package nor listed as missing in manifest.json")
        for f in snapshot.files_of(folder):
            text = f.read_text(encoding="utf-8", errors="replace")
            rel = f.relative_to(ROOT).as_posix()
            for m in SKILL_PATH.finditer(text):
                counts["skill paths"] += 1
                target, rest = m.group(1), m.group(2).rstrip(".")
                if target not in skills:
                    bad.append(f"{rel}: {m.group(0)} names no package skill")
                elif rest and not (skills[target] / rest.lstrip("/")).exists():
                    bad.append(f"{rel}: {m.group(0)} is not a file of {target}")
            for m in LOCAL_REF.finditer(CODE_BLOCK.sub("", text) if f.suffix == ".md" else text):
                counts["local files"] += 1
                if not any((d / m.group(1)).exists() for d in [folder, *skills.values()]):
                    bad.append(f"{rel}: {m.group(1)} exists in no skill folder")
    for bot in sorted((ROOT / "bots").iterdir()):
        kit = set(json.loads((bot / "kirobot.json").read_text())["files"]) | {"kirobot.json"}
        for f in sorted(bot.rglob("*")):
            if f.is_file() and f.suffix in (".md", ".json", ".py", ".html"):
                for m in BOT_REF.finditer(f.read_text(encoding="utf-8", errors="replace")):
                    counts["bot kit paths"] += 1
                    ref = m.group(1).rstrip(".")
                    if ref not in kit and not any(k.startswith(ref.rstrip("/") + "/") for k in kit):
                        bad.append(f"{f.relative_to(ROOT).as_posix()}: kirobot/{ref} is not in the {bot.name} kit")
    for f in [ROOT / "README.md", ROOT / "FORMAT.md", *sorted((ROOT / "tools").glob("*.py")), *sorted((ROOT / "bots").rglob("*.md"))]:
        bot = ROOT / "bots" / f.relative_to(ROOT).parts[1] if f.relative_to(ROOT).parts[0] == "bots" else None
        for m in ROOT_REF.finditer(f.read_text(encoding="utf-8")):
            counts["package paths"] += 1
            if not (ROOT / m.group(1)).exists() and not (bot and (bot / m.group(1)).exists()):
                bad.append(f"{f.relative_to(ROOT).as_posix()}: {m.group(1)} does not exist")
    say(f"checked {counts}; skills named but not shipped (manifest 'missing'): {sorted(external) or 'none'}")
    for b in bad[:20]:
        say("  dangling:", b)
    assert not bad, f"{len(bad)} dangling reference(s)"


STEP = re.compile(r"^\s*\d+[.)]\s+\S")
HEAD = re.compile(r"^(#{1,6})\s+(.*)")
FENCE = re.compile(r"^\s*(```|~~~)")
SCORE = re.compile(r"^\s*-\s*Score:\s*(yes|no)\b", re.I | re.M)


def doc_structure(text: str) -> tuple[list, list]:
    """Sections as [level, heading, numbered steps], and the Score sequence of an eval case."""
    if text.startswith("---\n") and text.find("\n---", 4) > 0:
        text = text[text.find("\n---", 4) + 4:]
    secs, scores, fence = [[0, "(top)", 0]], [], None
    for line in text.split("\n"):
        f = FENCE.match(line)
        if f:
            fence = f.group(1) if fence is None else (None if f.group(1) == fence else fence)
            continue
        if fence:
            continue
        h = HEAD.match(line)
        if h:
            secs.append([len(h.group(1)), h.group(2).strip(), 0])
        elif STEP.match(line):
            secs[-1][2] += 1
        s = SCORE.match(line)
        if s:
            scores.append(s.group(1).lower())
    return secs, scores


def test_skill_steps_match_source():
    """Each skill keeps the headings and numbered steps of the copy it was made from.

    Needs the original package: KIROBOTS_SOURCE=<its root>, and KIROBOTS_RENAMES=<a JSON file
    {"dirs": {old: new}, "files": {old: new or null}}> for renamed or dropped paths. Every difference
    must be listed, with its reason, in OSS-REPORT.md at the repo root. Skipped when either is unset.
    """
    src, ren = os.environ.get("KIROBOTS_SOURCE"), os.environ.get("KIROBOTS_RENAMES")
    if not src or not ren:
        say("SKIPPED: set KIROBOTS_SOURCE and KIROBOTS_RENAMES to compare with the package these skills came from")
        return
    src_skills, renames = Path(src) / "skills", json.loads(Path(ren).read_text())
    report = (ROOT / "OSS-REPORT.md").read_text() if (ROOT / "OSS-REPORT.md").is_file() else ""

    def oss_path(rel):
        if rel in renames.get("files", {}):
            return renames["files"][rel]
        for a, b in sorted(renames.get("dirs", {}).items(), key=lambda x: -len(x[0])):
            if rel == a or rel.startswith(a + "/"):
                return b + rel[len(a):]
        return rel
    diffs, compared, steps = [], 0, 0
    for p in sorted(src_skills.rglob("*")):
        rel = p.relative_to(src_skills).as_posix()
        if not p.is_file() or rel in ("manifest.json", "DEPENDENCIES.md"):
            continue
        dst = oss_path(rel)
        if dst is None:
            diffs.append(f"DROPPED FILE {rel}")
            continue
        q = ROOT / "skills" / dst
        if not q.is_file():
            diffs.append(f"MISSING {dst}")
            continue
        if p.suffix != ".md":
            continue
        compared += 1
        (sa, ca), (sb, cb) = doc_structure(p.read_text(errors="replace")), doc_structure(q.read_text(errors="replace"))
        steps += sum(s[2] for s in sa)
        if [s[0] for s in sa] != [s[0] for s in sb]:
            diffs.append(f"HEADINGS {dst}")
        else:
            diffs += [f"STEPS {dst} section {i}" for i, (x, y) in enumerate(zip(sa, sb)) if x[2] != y[2]]
        if ca != cb:
            diffs.append(f"SCORES {dst}")
    unlisted = [d for d in diffs if f"`{d}`" not in report]
    say(f"{compared} markdown files compared ({steps} numbered steps in the source); differences: {len(diffs)}, "
        f"listed with a reason in OSS-REPORT.md: {len(diffs) - len(unlisted)}")
    for d in diffs:
        say(("  listed:   " if d not in unlisted else "  UNLISTED: ") + d)
    assert not unlisted, unlisted[:10]


def test_skill_scripts_run():
    """The scripts inside skills still run."""
    work = fresh("skill-scripts")
    sk = ROOT / "skills"
    repo = work / "repo"
    run(["git", "init", "-q", "-b", "main", str(repo)])
    (repo / "src").mkdir()
    (repo / "src" / "a.ts").write_text("export const a = 1;\n")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    base = git(repo, "rev-parse", "HEAD").strip()
    good = ("## What changed\n- Adds b.\n\n## Why we are making this change\nUsers need b.\n\n## Alternatives & Tradeoffs\nNone.\n\n"
            "## How to test / Test results and coverage\n1. Run the tests.\n\n```\nnpm test\n2 passed\n```\nCoverage: Not measured\n")
    (work / "GOOD.md").write_text(good)
    (work / "BAD.md").write_text(good + "\n## Notes\n" + "word " * 220 + "\n")
    chk = sk / "warden" / "for-warden" / "scripts" / "check-description.sh"
    c1, o1 = run(["bash", str(chk), str(work / "GOOD.md")])
    c2, o2 = run(["bash", str(chk), str(work / "BAD.md")])
    say(f"check-description.sh good -> exit {c1} {o1.strip()!r}; bad -> exit {c2} {o2.strip().splitlines()[:2]}")
    assert c1 == 0 and "PASS" in o1 and c2 == 1 and "extra heading" in o2 and "limit 200" in o2
    pre = sk / "warden" / "warden" / "scripts" / "precheck.sh"
    (repo / "src" / "b.ts").write_text("export const b = 2;\n")
    git(repo, "add", "-N", ".")
    c3, o3 = run(["bash", str(pre), base, str(work / "GOOD.md")], cwd=repo)
    (repo / "src" / "c.ts").write_text("// a new comment\nuseEffect(() => {});\n")
    git(repo, "add", "-N", ".")
    c4, o4 = run(["bash", str(pre), base, str(work / "BAD.md")], cwd=repo)
    say(f"precheck.sh clean change -> exit {c3} {o3.strip().splitlines()[-1]!r}; "
        f"comment + useEffect + bad description -> exit {c4} {[l for l in o4.splitlines() if l.startswith('FAIL')]}")
    assert c3 == 0 and "PASS: precheck" in o3
    assert c4 == 1 and "FAIL [useEffect]" in o4 and "FAIL [new code comment]" in o4 and "extra heading" in o4
    log = work / "logs" / "decisions.tsv"
    lg = sk / "deps" / "show-me-your-work" / "scripts" / "log.sh"
    r1 = run(["bash", str(lg), str(log), "plan", "split by seam", "two owners", "ls", "ok"])
    r2 = run(["bash", str(lg), str(log), "verify", "=SUM(1)", "formula guard", "-", "ok"])
    rows = log.read_text().splitlines()
    say(f"log.sh: exits {r1[0]},{r2[0]}; {len(rows)} lines; formula cell written as {rows[-1].split(chr(9))[2]!r}")
    assert r1[0] == r2[0] == 0 and rows[0].startswith("ts\tphase") and len(rows) == 3 and "\t'=SUM(1)\t" in rows[-1]
    code, out = run(["bash", "-n", str(sk / "deps" / "diagnosing-bugs" / "scripts" / "hitl-loop.template.sh")])
    say(f"hitl-loop.template.sh: bash -n exit {code}")
    assert code == 0, out
    st = sk / "deps" / "statechart" / "scripts"
    imports = [(f, m.group(1)) for f in sorted(st.rglob("*.ts"))
               for m in re.finditer(r"""from\s+["'](\.{1,2}/[^"']+)["']""", f.read_text())]
    broken = [f"{f.relative_to(st)} -> {i}" for f, i in imports if not (f.parent / i).exists()]
    code, out = run(["sh", str(st / "statechart"), "--help"], timeout=120)
    say(f"statechart: {len(imports)} relative imports, {len(broken)} broken; wrapper --help -> exit {code} "
        f"{out.strip().splitlines()[:1]}")
    assert not broken, broken[:5]
    if code == 127 and "statechart needs" in out:
        say("  SKIPPED the run itself: no TypeScript runtime here (Node 22.18+, Bun or Deno); the wrapper said so")
    else:
        assert code == 0, out[-400:]


def test_warden_evals_fixtures():
    """warden-evals ships no cases (they quote private reviews); its case template must parse, and results.tsv is header-only."""
    d = ROOT / "skills" / "warden" / "warden-evals"
    assert not (d / "cases").exists(), "warden-evals must not ship cases: they quote private reviews"
    text = (d / "SKILL.md").read_text()
    tmpl = re.search(r"^```\n(# .*?)^```", text, re.S | re.M).group(1)
    for field in ("PR", "Package", "Revision", "Diff"):
        assert re.search(rf"^- {field}:", tmpl, re.M), f"case template: no '- {field}:' line"
    scores, blocks = SCORE.findall(tmpl), re.findall(r"^### \d+\s*$", tmpl, re.M)
    assert scores and len(scores) == len(blocks), (len(scores), len(blocks))
    rows = (d / "results.tsv").read_text().splitlines()
    assert rows == ["date\tskill\tskill change\tcase\tcaught\ttotal"], rows
    say(f"no cases shipped; case template has {len(blocks)} scored comment block(s); results.tsv is header-only")


TESTS = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
ORDER = ["test_pack_check_all", "test_pack_refuses_planted_secrets", "test_script_jobs_fake_ctx", "test_cron_preview_real",
         "test_install_dry_run_cards", "test_grep_bundles_names_and_denylist", "test_dashboard_fields_match",
         "test_tracked_files_generic_scan", "test_third_party_notices", "test_references_resolve", "test_skill_steps_match_source",
         "test_skill_scripts_run", "test_warden_evals_fixtures", "test_skill_copies_match_manifest",
         "test_skills_py_fake_home", "test_lean_examples_planted_bugs"]


def main(argv) -> int:
    unlisted = sorted(n for n in globals() if n.startswith("test_") and n not in ORDER)
    if unlisted:
        print(f"FAIL: tests not in ORDER, so they would never run: {unlisted}")
        return 1
    tests = [globals()[n] for n in ORDER]
    if argv:
        tests = [t for t in tests if any(w in t.__name__ for w in argv)]
    BASE.mkdir(parents=True, exist_ok=True)
    failed = 0
    t0 = time.time()
    for t in tests:
        print(f"== {t.__name__}")
        s = time.time()
        try:
            t()
            print(f"PASS {t.__name__} ({time.time() - s:.1f}s)")
        except Exception as e:
            failed += 1
            print(f"FAIL {t.__name__}: {type(e).__name__}: {str(e)[:400]}")
            traceback.print_exc(limit=2)
    print(f"\n{len(tests) - failed}/{len(tests)} passed in {time.time() - t0:.0f}s")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

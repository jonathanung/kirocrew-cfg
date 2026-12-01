#!/usr/bin/env python3
"""Put this package's skills into a Kiro Crew install, and bring live edits back.

    python3 tools/skills.py status [names]            new / same / package newer / changed locally
    python3 tools/skills.py install [names|--all]     copy only the missing ones
    python3 tools/skills.py update  [names|--all]     replace changed ones (backup first)
    python3 tools/skills.py rollback <name>           restore the newest backup
    python3 tools/skills.py pull [names]              copy live skills back into the package

Every write command takes --dry-run and prints each file it would touch.
--home <dir> points it at another home (tests use a fake one). Default: $HOME.

The skills: skills/warden/*, skills/project/*, skills/deps/* and skills/kirobot. A new
skill goes to ~/.kiro/crew/skills/<name>; an installed one is updated where it is. The
project overlay templates (skills/project/*) install only when named.
A skill is "managed" when its installed folder holds .kirocrew-managed or
.builtin-skill-provenance; update refuses those without --force-managed.
Backups: ~/.kiro/crew/skill-backups/<name>/<UTC stamp>/. Receipts (what was last
installed from here, the base for "changed locally"): ~/.kiro/crew/skill-backups/.receipts/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
sys.path.insert(0, str(ROOT / "tools"))
import snapshot  # noqa: E402

RESTART_NOTE = ("Note: the Kiro Crew docs (search_docs 'skills') name no gateway restart for a copied skill. "
                "A session lists skills when it starts, so open a new chat to see it in the summary. "
                "Skills under ~/.kiro/skills are in the catalog only when that folder is in "
                "Settings > Skills > Extra skill paths.")


def package_skills() -> dict[str, Path]:
    out = {}
    for group in snapshot.GROUPS:
        base = SKILLS / group
        for d in sorted(base.iterdir()) if base.is_dir() else []:
            if (d / "SKILL.md").is_file():
                out[d.name] = d
    if (SKILLS / "kirobot" / "SKILL.md").is_file():
        out["kirobot"] = SKILLS / "kirobot"
    return out


def meta() -> dict:
    try:
        return json.loads((SKILLS / "manifest.json").read_text(encoding="utf-8")).get("skills", {})
    except (OSError, ValueError):
        return {}


def files(folder: Path) -> dict[str, bytes]:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in snapshot.files_of(folder)} if folder.is_dir() else {}


def norm(home: Path, data: dict[str, bytes]) -> dict[str, str]:
    """sha256 per file after the same home-path -> ~ swap the package copies had."""
    pat = snapshot.home_path_re(home)
    out = {}
    for rel, raw in data.items():
        try:
            raw = pat.sub("~", raw.decode("utf-8")).encode("utf-8")
        except UnicodeDecodeError:
            pass
        out[rel] = hashlib.sha256(raw).hexdigest()
    return out


class Install:
    def __init__(self, home: Path):
        self.home = home
        self.crew = home / ".kiro" / "crew" / "skills"
        self.kiro = home / ".kiro" / "skills"
        self.backups = home / ".kiro" / "crew" / "skill-backups"
        self.receipts = self.backups / ".receipts"
        self.managed = snapshot.managed_names(home)
        self.meta = meta()

    def installed(self, name: str) -> Path | None:
        for cand in [self.crew / name, *sorted(self.crew.glob(f"*/{name}")), self.kiro / name]:
            if (cand / "SKILL.md").is_file():
                return cand
        return None

    def target(self, name: str) -> Path:
        return self.installed(name) or self.crew / name

    def receipt(self, name: str) -> dict | None:
        try:
            return json.loads((self.receipts / f"{name}.json").read_text(encoding="utf-8")).get("files")
        except (OSError, ValueError):
            return None

    def state(self, name: str, pkg: Path) -> tuple[str, list[str]]:
        dest = self.installed(name)
        if dest is None:
            return "new", []
        p = norm(self.home, files(pkg))
        i = norm(self.home, files(dest))
        changed = sorted(r for r in set(p) | set(i) if p.get(r) != i.get(r))
        if not changed:
            return "same", []
        base = self.receipt(name) or self.meta.get(name, {}).get("files")
        if base is None:
            return "differs (no base to tell which side changed)", changed
        if i == base:
            return "package newer", changed
        if p == base:
            return "installed copy changed locally", changed
        return "both changed", changed


def stamp() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def write_tree(src_files: dict[str, bytes], dest: Path, dry: bool) -> None:
    for rel, data in sorted(src_files.items()):
        print(("  would write " if dry else "  write ") + str(dest / rel))
        if not dry:
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            (dest / rel).write_bytes(data)


def backup(inst: Install, name: str, dest: Path, dry: bool) -> Path:
    b = inst.backups / name / stamp()
    print(("  would back up " if dry else "  back up ") + f"{dest} -> {b}")
    if not dry:
        shutil.copytree(dest, b)
    return b


def save_receipt(inst: Install, name: str, pkg: Path, dry: bool) -> None:
    path = inst.receipts / f"{name}.json"
    print(("  would write " if dry else "  write ") + str(path))
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"at": stamp(), "files": norm(inst.home, files(pkg))}, indent=1) + "\n", encoding="utf-8")


def pick(names, all_, pkgs: dict[str, Path], inst: Install) -> list[str]:
    if names:
        bad = [n for n in names if n not in pkgs]
        if bad:
            raise SystemExit(f"not in the package: {', '.join(bad)}")
        return list(names)
    if all_:
        return [n for n in pkgs if not inst.meta.get(n, {}).get("project_specific")]
    raise SystemExit("name skills or pass --all")


def show_diff(inst: Install, name: str, pkg: Path, rels: list[str]) -> None:
    dest = inst.installed(name)
    for rel in rels[:10]:
        a = (dest / rel).read_text(encoding="utf-8", errors="replace").splitlines() if (dest / rel).is_file() else []
        b = (pkg / rel).read_text(encoding="utf-8", errors="replace").splitlines() if (pkg / rel).is_file() else []
        for line in list(difflib.unified_diff(a, b, f"installed/{name}/{rel}", f"package/{name}/{rel}", lineterm="", n=1))[:60]:
            print("    " + line)


def cmd_status(a, inst: Install, pkgs) -> int:
    names = a.names or list(pkgs)
    for n in names:
        st, changed = inst.state(n, pkgs[n])
        flags = [f for f, on in (("managed", n in inst.managed), ("project-specific", inst.meta.get(n, {}).get("project_specific"))) if on]
        where = inst.installed(n) or inst.target(n)
        print(f"{n:36} {st:44} {len(changed):3} file(s) {('[' + ', '.join(flags) + '] ') if flags else ''}{where}")
    return 0


def cmd_install(a, inst: Install, pkgs) -> int:
    done = 0
    for n in pick(a.names, a.all, pkgs, inst):
        st, _ = inst.state(n, pkgs[n])
        if st != "new":
            print(f"skip {n}: {st}")
            continue
        dest = inst.target(n)
        print(f"install {n} -> {dest}")
        write_tree(files(pkgs[n]), dest, a.dry_run)
        save_receipt(inst, n, pkgs[n], a.dry_run)
        done += 1
    if done:
        print(RESTART_NOTE)
    return 0


def cmd_update(a, inst: Install, pkgs) -> int:
    refused = 0
    done = 0
    for n in pick(a.names, a.all, pkgs, inst):
        st, changed = inst.state(n, pkgs[n])
        if st in ("same", "new"):
            print(f"skip {n}: {st}" + (" (use install)" if st == "new" else ""))
            continue
        if n in inst.managed and not a.force_managed:
            print(f"REFUSED {n}: managed by the skill manager; pass --force-managed to replace it anyway")
            refused += 1
            continue
        if st != "package newer" and not a.force:
            print(f"REFUSED {n}: {st}; the installed copy has edits the package lacks. Diff (installed -> package):")
            show_diff(inst, n, pkgs[n], changed)
            print(f"  Keep them with `tools/skills.py pull {n}`, or pass --force to replace (a backup is made first).")
            refused += 1
            continue
        dest = inst.installed(n)
        print(f"update {n} ({st}) -> {dest}")
        backup(inst, n, dest, a.dry_run)
        for rel in sorted(set(files(dest)) - set(files(pkgs[n]))):
            print(("  would remove " if a.dry_run else "  remove ") + str(dest / rel))
            if not a.dry_run:
                (dest / rel).unlink()
        write_tree(files(pkgs[n]), dest, a.dry_run)
        save_receipt(inst, n, pkgs[n], a.dry_run)
        done += 1
    if done:
        print(RESTART_NOTE)
    return 1 if refused else 0


def cmd_rollback(a, inst: Install, pkgs) -> int:
    n = a.name
    root = inst.backups / n
    stamps = sorted(d for d in root.iterdir() if d.is_dir()) if root.is_dir() else []
    if not stamps:
        raise SystemExit(f"no backup for {n} under {root}")
    newest = stamps[-1]
    dest = inst.installed(n) or inst.target(n)
    print(f"rollback {n}: {newest} -> {dest}")
    if dest.exists():
        print(("  would move aside " if a.dry_run else "  move aside ") + f"{dest} -> {root / ('pre-rollback-' + stamp())}")
        if not a.dry_run:
            shutil.move(str(dest), str(root / ("pre-rollback-" + stamp())))
    write_tree(files(newest), dest, a.dry_run)
    if not a.dry_run:
        shutil.rmtree(newest)  # used: the next rollback goes one further back
        (inst.receipts / f"{n}.json").unlink(missing_ok=True)
    return 0


def cmd_pull(a, inst: Install, pkgs) -> int:
    names = a.names or [n for n in pkgs if n != "kirobot"]
    pat = snapshot.home_path_re(inst.home)
    for n in names:
        if n not in pkgs:
            raise SystemExit(f"not in the package: {n}")
        src = inst.installed(n)
        if src is None:
            print(f"skip {n}: not installed")
            continue
        planned, _ = snapshot.plan_copy(src, pat)
        dest = pkgs[n]
        same = {r: d for r, d in planned.items() if (dest / r).is_file() and (dest / r).read_bytes() == d}
        print(f"pull {n}: {src} -> {dest} ({len(planned) - len(same)} changed)")
        for rel in sorted(set(files(dest)) - set(planned)):
            print(("  would remove " if a.dry_run else "  remove ") + str(dest / rel))
            if not a.dry_run:
                (dest / rel).unlink()
        write_tree({r: d for r, d in planned.items() if r not in same}, dest, a.dry_run)
    if a.dry_run:
        print("would refresh skills/manifest.json, VERSIONS.md, skills/DEPENDENCIES.md")
        return 0
    groups = [n for n in names if n != "kirobot"]
    return snapshot.build(inst.home, False, only=set(groups)) if groups else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--home", default=os.path.expanduser("~"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status"); s.add_argument("names", nargs="*")
    for c in ("install", "update"):
        s = sub.add_parser(c); s.add_argument("names", nargs="*"); s.add_argument("--all", action="store_true")
        s.add_argument("--dry-run", action="store_true")
        if c == "update":
            s.add_argument("--force", action="store_true"); s.add_argument("--force-managed", action="store_true")
    s = sub.add_parser("rollback"); s.add_argument("name"); s.add_argument("--dry-run", action="store_true")
    s = sub.add_parser("pull"); s.add_argument("names", nargs="*"); s.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    inst = Install(Path(a.home).expanduser())
    pkgs = package_skills()
    return {"status": cmd_status, "install": cmd_install, "update": cmd_update,
            "rollback": cmd_rollback, "pull": cmd_pull}[a.cmd](a, inst, pkgs)


if __name__ == "__main__":
    sys.exit(main())

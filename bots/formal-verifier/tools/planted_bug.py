#!/usr/bin/env python3
"""Planted-bug check: does each spec catch the bug it claims to catch?

For every `-- @plant: <good code> ==> <buggy code>` marker in a .lean file, copy
the Lake project to a scratch folder, swap that one piece of the model, and run
`lake build`. A red build means the proofs bite. Two audit probes run too: a
proof replaced by `sorry`, and an added axiom (only the audit can catch that).
The good project must be green first.

    python3 planted_bug.py <lake project> [--keep] [--timeout 600]

Exit 0 when the baseline is green and every plant and probe turns the build red.
It never edits the project you point it at.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PLANT = re.compile(r"^(?P<code>.*?)\s*--\s*@plant:\s*(?P<good>.+?)\s+==>\s+(?P<bad>.+?)\s*$")


def lake(project: Path, timeout: int) -> tuple[bool, str]:
    env = dict(os.environ)
    elan = Path(os.path.expanduser("~/.elan/bin"))
    if elan.is_dir():
        env["PATH"] = f"{elan}:{env.get('PATH', '')}"
    if shutil.which("lake", path=env["PATH"]) is None:
        return False, "lake not found: install elan first (playbooks/lean-setup.md)"
    try:
        p = subprocess.run(["lake", "build"], cwd=project, capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return False, f"timed out after {timeout} s"
    out = (p.stdout + p.stderr).strip().splitlines()
    errs = [l for l in out if "error" in l.lower()]
    return p.returncode == 0, (errs[0] if errs else (out[-1] if out else ""))[:200]


def plants(project: Path):
    for f in sorted(project.rglob("*.lean")):
        if ".lake" in f.parts:
            continue
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines()):
            m = PLANT.match(line)
            if m and m.group("good") in m.group("code"):
                yield f.relative_to(project), i, m.group("good"), m.group("bad")


def copy(project: Path, root: Path, name: str) -> Path:
    dst = root / name
    shutil.copytree(project, dst, ignore=shutil.ignore_patterns(".git"))
    return dst


def first_spec(project: Path) -> Path | None:
    for f in sorted(project.rglob("*.lean")):
        if ".lake" not in f.parts and "Audit" not in f.name and f.parent != project:
            return f.relative_to(project)
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--keep", action="store_true", help="keep the scratch copies")
    ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args(argv)
    project = Path(a.project).resolve()
    work = Path(tempfile.mkdtemp(prefix="planted-", dir=os.environ.get("KIROCREW_SCRATCH") or None))
    rows, ok_all = [], True
    try:
        green, note = lake(copy(project, work, "baseline"), a.timeout)
        rows.append(("baseline", "green", "green" if green else "red", green, note))
        ok_all &= green
        for n, (rel, i, good, bad) in enumerate(plants(project), 1):
            d = copy(project, work, f"plant-{n}")
            lines = (d / rel).read_text(encoding="utf-8").splitlines()
            code = lines[i].split("--", 1)[0]
            lines[i] = code.replace(good, bad, 1)
            (d / rel).write_text("\n".join(lines) + "\n", encoding="utf-8")
            green, note = lake(d, a.timeout)
            rows.append((f"plant {rel}:{i + 1}", "red", "green" if green else "red", not green, note))
            ok_all &= not green
        spec = first_spec(project)
        if spec is not None:
            ns = "FV.PlantProbe"
            for name, text in (("sorry", f"\ntheorem {ns}.sorry_probe : (1 : Nat) = 1 := by sorry\n"),
                               ("axiom", f"\naxiom {ns}.cheat : False\ntheorem {ns}.axiom_probe : (9 : Nat) ≤ 8 := {ns}.cheat.elim\n")):
                d = copy(project, work, f"probe-{name}")
                with (d / spec).open("a", encoding="utf-8") as f:
                    f.write(text)
                green, note = lake(d, a.timeout)
                rows.append((f"probe {name}", "red", "green" if green else "red", not green, note))
                ok_all &= not green
    finally:
        if not a.keep:
            shutil.rmtree(work, ignore_errors=True)
    print(f"{'case':44} {'want':5} {'got':5} ok  first error")
    for case, want, got, ok, note in rows:
        print(f"{case:44} {want:5} {got:5} {'yes' if ok else 'NO ':3} {note}")
    print("PLANTED-BUG CHECK:", "PASS" if ok_all and len(rows) > 1 else "FAIL")
    return 0 if ok_all and len(rows) > 1 else 1


if __name__ == "__main__":
    sys.exit(main())

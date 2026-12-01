#!/usr/bin/env python3
"""Snapshot the review skills and their dependencies from a Kiro Crew install into skills/.

  skills/warden/<name>/  the 8 generic review skills
  skills/project/<name>/ project overlay templates; never bulk-installed
  skills/deps/<name>/    every skill they really reference, one level deeper too
  skills/manifest.json   source, version, mtime, sha256, path replacements, needs
  skills/DEPENDENCIES.md skill -> needs -> where found -> managed?
  VERSIONS.md            the same facts for people

Sources are the installed skills, found by name under ~/.kiro/skills and
~/.kiro/crew/skills. They are read, never edited. In the copies only, an
absolute home path becomes `~`; each replacement is listed.

    python3 tools/snapshot.py                 # refresh copies and the three files
    python3 tools/snapshot.py --check         # compare copies with sources only
    python3 tools/snapshot.py --home <dir>    # read sources from another home
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

PACKAGE_VERSION = "1.0.0"
WARDEN = ("warden", "warden-core", "warden-dev", "warden-evals", "warden-orchestrator",
          "warden-formal-verification", "create-warden", "for-warden")
# Per-project overlay templates. They live in skills/project/ and install only when named.
PROJECT = ("warden-example",)
PROJECT_SPECIFIC = set(PROJECT)
GROUPS = ("warden", "project", "deps")
SKILL_ROOTS = (".kiro/skills", ".kiro/crew/skills")
# Words the "use the X skill" pattern catches that name no skill:
# "the package skill" means warden-<package>; "the generated skill" is the
# one create-formal-verification-skill writes. Neither is an installed skill.
NOT_SKILLS = {"package", "generated", "this", "that", "same", "right", "other", "new", "a", "the",
              "model-invoked", "user-invoked"}
# A skill folder holding one of these is owned by Kiro Crew or an app, not by you.
MANAGED_MARKERS = (".kirocrew-managed", ".builtin-skill-provenance")
SKIP_NAMES = {"__pycache__", ".DS_Store", *MANAGED_MARKERS}  # a marker belongs to the install, not the package

BACKTICK = re.compile(r"`([a-z0-9][a-z0-9-]{1,60})`")
PATH_REF = re.compile(r"skills/([a-z0-9][a-z0-9-]+)/")
WORDING = re.compile(r"\b(?:load|loads|loading|use|uses|read|reads|run|runs|invoke|follow|follows|apply|see)\s+"
                     r"(?:the\s+)?`?([a-z0-9][a-z0-9-]+)`?\s+skill\b", re.I)
BOLD = re.compile(r"\*\*([a-z0-9][a-z0-9-]+)\*\*\s+(principle\s+)?skill\b")


def now_z() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def home_path_re(home: Path) -> re.Pattern[str]:
    forms = {str(home), str(home.resolve())}
    return re.compile("|".join(re.escape(a) for a in sorted(forms, key=len, reverse=True)) + r"(?=/|\b)")


def installed_skills(home: Path) -> dict[str, Path]:
    """name -> folder, for every SKILL.md under the two skill roots (one group level deep)."""
    found: dict[str, Path] = {}
    for rel in SKILL_ROOTS:
        root = home / rel
        if not root.is_dir():
            continue
        for p in sorted(root.glob("*/SKILL.md")) + sorted(root.glob("*/*/SKILL.md")):
            found.setdefault(p.parent.name, p.parent)
    return found


def managed_names(home: Path) -> set[str]:
    return {name for name, folder in installed_skills(home).items()
            if any((folder / m).exists() for m in MANAGED_MARKERS)}


def references(folder: Path, installed: dict[str, Path]) -> dict[str, list[str]]:
    """Skill names a folder really references, with how: backtick, path, wording."""
    refs: dict[str, set[str]] = {}
    for f in files_of(folder):
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for m in BACKTICK.finditer(text):
            if m.group(1) in installed:
                refs.setdefault(m.group(1), set()).add("backtick")
        for m in PATH_REF.finditer(text):
            refs.setdefault(m.group(1), set()).add("path")
        for m in BOLD.finditer(text):
            name = m.group(1)
            if m.group(2) and f"principle-{name}" in installed:
                name = f"principle-{name}"  # "the **x** principle skill" is the skill principle-x
            if name not in NOT_SKILLS:
                refs.setdefault(name, set()).add("wording")
        for m in WORDING.finditer(text):
            name = m.group(1).lower()
            if name not in NOT_SKILLS:
                refs.setdefault(name, set()).add("wording")
    refs.pop(folder.name, None)
    return {k: sorted(v) for k, v in sorted(refs.items())}


def files_of(src: Path):
    for p in sorted(src.rglob("*")):
        if p.is_file() and not any(part in SKIP_NAMES for part in p.parts) and p.suffix != ".pyc":
            yield p


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def version_field(skill_md: Path) -> str:
    m = re.match(r"---\n(.*?)\n---", skill_md.read_text(encoding="utf-8", errors="replace"), re.S)
    v = re.search(r"^version:\s*(\S+)", m.group(1), re.M) if m else None
    return v.group(1) if v else ""


def plan_copy(src: Path, pat: re.Pattern[str]) -> tuple[dict[str, bytes], list[dict]]:
    planned, reps = {}, []
    for p in files_of(src):
        rel = p.relative_to(src).as_posix()
        raw = p.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            planned[rel] = raw
            continue
        out = []
        for i, line in enumerate(text.split("\n"), 1):
            new = pat.sub("~", line)
            if new != line:
                reps.append({"file": rel, "line": i})
            out.append(new)
        planned[rel] = "\n".join(out).encode("utf-8")
    return planned, reps


def tilde(home: Path, p: Path) -> str:
    try:
        return "~/" + p.relative_to(home).as_posix()
    except ValueError:
        return p.as_posix()


def build(home: Path, check_only: bool, only: set[str] | None = None) -> int:
    """Copy sources into skills/. With `only`, copy just those names and keep the rest as packaged."""
    pat = home_path_re(home)
    installed = installed_skills(home)
    managed = managed_names(home)
    entries: dict[str, dict] = {}
    missing: dict[str, set[str]] = {}

    def add(name: str, src: Path, group: str, level: int) -> None:
        skill_md = src / "SKILL.md"
        st = skill_md.stat()
        entries[name] = {
            "group": "project" if name in PROJECT_SPECIFIC else group, "level": level, "source": tilde(home, src),
            "version": version_field(skill_md),
            "mtime": dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "skill_md_sha256": sha256(skill_md), "managed": name in managed,
            "project_specific": name in PROJECT_SPECIFIC,
            "needs": references(src, installed), "_src": src,
        }

    old: dict[str, dict] = {}
    if only is not None:
        try:
            old = json.loads((SKILLS / "manifest.json").read_text(encoding="utf-8")).get("skills", {})
        except (OSError, ValueError):
            old = {}
    for name in WARDEN + PROJECT:
        src = installed.get(name)
        if src is None:
            if only is not None and name not in only and name in old:
                entries[name] = dict(old[name])
                continue
            print(f"MISSING source: no installed skill named {name} under ~/" + " or ~/".join(SKILL_ROOTS), file=sys.stderr)
            return 2
        add(name, src, "warden", 0)
    frontier = [n for n in WARDEN + PROJECT if "_src" in entries[n]]
    for level in (1, 2):  # direct deps, then one level deeper
        nxt = []
        for owner in frontier:
            for dep in entries[owner]["needs"]:
                if dep in entries:
                    continue
                if dep not in installed:
                    missing.setdefault(dep, set()).add(owner)
                    continue
                add(dep, installed[dep], "deps", level)
                nxt.append(dep)
        frontier = nxt
    # a skill met deeper than level 2 is named but not copied
    for owner in frontier:
        for dep in entries[owner]["needs"]:
            if dep not in entries:
                missing.setdefault(dep, set()).add(owner + " (level 3, not copied)")

    if only is not None:  # a partial pull keeps every other packaged skill as it was
        for name, e in old.items():
            if name not in entries:
                entries[name] = dict(e)
        for name in list(missing):
            if name in entries:
                del missing[name]
    drift = 0
    for name, e in list(entries.items()):
        if only is not None and name not in only and name in old:
            entries[name] = dict(old[name])  # not pulled: keep what the package holds
            continue
        if "_src" not in e:
            continue
        planned, reps = plan_copy(e["_src"], pat)
        e["files"] = {rel: hashlib.sha256(data).hexdigest() for rel, data in planned.items()}
        e["replacements"] = reps
        dest = SKILLS / e["group"] / name
        if check_only:
            for rel, data in planned.items():
                if not (dest / rel).is_file() or (dest / rel).read_bytes() != data:
                    print(f"DRIFT {e['group']}/{name}/{rel}")
                    drift += 1
            continue
        if dest.exists():
            shutil.rmtree(dest)
        for rel, data in planned.items():
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            (dest / rel).write_bytes(data)
            shutil.copymode(e["_src"] / rel, dest / rel)
    if check_only:
        print("snapshot check:", "OK" if not drift else f"{drift} file(s) differ")
        return 1 if drift else 0
    # drop stale copies of skills no longer referenced (full refresh only)
    for group in GROUPS if only is None else ():
        for d in (SKILLS / group).iterdir() if (SKILLS / group).is_dir() else []:
            if d.is_dir() and d.name not in entries:
                shutil.rmtree(d)
    for e in entries.values():
        e.pop("_src", None)
    manifest = {"generated_at": now_z(), "skills": entries,
                "missing": {k: sorted(v) for k, v in sorted(missing.items())}}
    (SKILLS / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    write_versions(manifest)
    write_dependencies(manifest)
    print(f"copied {sum(e['group'] == 'warden' for e in entries.values())} review skills, "
          f"{sum(e['group'] == 'project' for e in entries.values())} project skills and "
          f"{sum(e['group'] == 'deps' for e in entries.values())} dependencies; {len(missing)} missing")
    return 0


def write_versions(m: dict) -> None:
    out = ["# VERSIONS", "", f"Package version {PACKAGE_VERSION}. Every bot bundle starts at 1.0.0 (`version` in its kirobot.json).", "",
           f"Snapshot taken {m['generated_at']} by `tools/snapshot.py`. The originals were read, never edited.",
           "Refresh: `python3 tools/snapshot.py`. Drift check: `python3 tools/snapshot.py --check`.",
           "Live edits come back with `python3 tools/skills.py pull`, which re-runs this.", ""]
    for group, title in (("warden", "Review skills (`skills/warden/`)"), ("project", "Project-specific skills (`skills/project/`)"),
                         ("deps", "Dependencies (`skills/deps/`)")):
        out += [f"## {title}", "", "| Skill | Source | version | SKILL.md mtime (UTC) | SKILL.md sha256 | Files |",
                "|---|---|---|---|---|---|"]
        for name, e in m["skills"].items():
            if e["group"] == group:
                out.append(f"| {name} | `{e['source']}` | {e['version'] or '-'} | {e['mtime']} | "
                           f"`{e['skill_md_sha256']}` | {len(e['files'])} |")
        out.append("")
    out += ["## Path replacements in the copies", ""]
    reps = [(n, r) for n, e in m["skills"].items() for r in e["replacements"]]
    out += [f"- `{m['skills'][n]['group']}/{n}/{r['file']}` line {r['line']}: absolute home path -> `~`" for n, r in reps] or [
        "None. No copied file held an absolute home path, so every copy is byte-for-byte its source."]
    out.append("")
    (ROOT / "VERSIONS.md").write_text("\n".join(out), encoding="utf-8")


def write_dependencies(m: dict) -> None:
    out = ["# Skill dependencies", "",
           "Found by `tools/snapshot.py`. A reference counts when it is a backticked name of an installed",
           "skill, a `skills/<name>/` path, or \"load / use / read / run the X skill\" wording. Plain English",
           "words do not count. \"Managed\" means the installed folder holds `" + "` or `".join(MANAGED_MARKERS) + "`;",
           "`tools/skills.py update` refuses those unless `--force-managed`.", "",
           "| Skill | Needs | Where found | Managed? | Note |", "|---|---|---|---|---|"]
    for name, e in m["skills"].items():
        needs = ", ".join(f"{d} ({'+'.join(k)})" for d, k in e["needs"].items()) or "-"
        note = "project-specific: copied, never installed by a bundle" if e["project_specific"] else (
            "review skill" if e["group"] == "warden" else f"dependency, level {e['level']}")
        out.append(f"| {name} | {needs} | `{e['source']}` | {'yes' if e['managed'] else 'no'} | {note} |")
    out += ["", "## Missing", ""]
    if m["missing"]:
        out += [f"- `{k}`: named by {', '.join(v)}; not in this package; install it yourself, or the step that names it is skipped." for k, v in m["missing"].items()]
    else:
        out.append("None. Every referenced skill was found and copied.")
    out += ["", "## What runs without a dependency", "",
            "Read from the lines that name each one. The two main reviewers and the publish gate in",
            "warden-core need none of them.",
            "",
            "| If this is absent | The step that loses it | What still runs |", "|---|---|---|",
            "| reply-like-me | warden-orchestrator: the style of a reply to a human review comment | the reply; its content comes from the loop's findings |",
            "| no-comments, unslop | warden-core step 2: read-only nit-pass checklists | the nit pass, without those lists |",
            "| blast-radius | warden-core: one read-only pass on a risky PR | both main reviewers |",
            "| interrogate | warden-core: the final pass on a risky PR | both main reviewers; the publish gate then rests on them alone |",
            "| why | warden-core step 5: why an old decision exists | the review; the question goes to the user |",
            "| correct | warden-core and warden-orchestrator: drafting a check for a repeated miss | the review; the miss stays a prose flag |",
            "| writing-for-agents | warden-core: the monthly skill tidy-up | everything else |",
            "| code-reviews | for-warden: handing the description to the code review tool (`gh`) | writing the description; posting is manual |",
            "| warden-example | warden: the template for a project overlay | the generic checklist in `warden` |",
            "| warden-dev's helpers (tdd, how, statechart, research, ...) | warden-dev: the matching writer step | the writer; it skips that helper |", ""]
    (SKILLS / "DEPENDENCIES.md").write_text("\n".join(out), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--home", default=os.path.expanduser("~"))
    a = ap.parse_args()
    return build(Path(a.home).expanduser(), a.check)


if __name__ == "__main__":
    sys.exit(main())

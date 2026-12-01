#!/usr/bin/env python3
"""Compare each copied skill in a kirobots-oss checkout with its upstream at the pinned commit.

    python3 tools/check_upstream.py [<path to a checkout>]   # default: this checkout

For each skill it fetches every file the copy ships from raw.githubusercontent.com at the
pinned commit, and reports one verdict:

    same body + Kiro notes   every file matches; SKILL.md only adds a '## Kiro Crew notes' tail
    same body, no Kiro notes every file is byte-for-byte the upstream file
    differs                  at least one file differs (changed line counts are listed)
    fetch failed             a file could not be fetched (network, or the path is gone)

It also checks that each upstream license file matches LICENSES/<name>.txt in the checkout.
Reads the checkout only. No credentials, no writes. Python 3.9+, standard library only.
Exit code: 0 when nothing failed to fetch, 1 otherwise.
"""
from __future__ import annotations

import difflib
import pathlib
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

PSTACK = ("cursor/plugins", "2776ddd2355d6d6c8747d3964600f28daf62f049", "pstack/skills/{}")
PSTACK_BB = ("cursor/plugins", "bb68f2365eceafa0cb2d253112f675acf5f144cc", "pstack/skills/{}")
MATT = ("mattpocock/skills", "4ae2317ddb22b046e26455e4f9c9b3aaaf62212d", "skills/{}")

# skill -> (repo, commit, upstream folder). Pins: stated in the copy's credit line, or
# (no credit line) the commit chosen in PROVENANCE.md, at which the copy was verified.
SKILLS = {
    "codebase-design": MATT[:2] + ("skills/engineering/codebase-design",),
    "diagnosing-bugs": MATT[:2] + ("skills/engineering/diagnosing-bugs",),
    "research": MATT[:2] + ("skills/engineering/research",),
    "grilling": MATT[:2] + ("skills/productivity/grilling",),
    "to-questionnaire": MATT[:2] + ("skills/productivity/to-questionnaire",),
    "writing-for-agents": MATT[:2] + ("skills/productivity/writing-for-agents",),
    "no-comments": PSTACK_BB[:2] + ("pstack/skills/no-comments",),
}
for name in (
    "create-formal-verification-skill statechart blast-radius correct figure-it-out how "
    "in-your-own-words interrogate ketchup principle-sequence-verifiable-units "
    "principle-type-system-discipline show-me-your-work tdd typescript-best-practices unslop why"
).split():
    SKILLS[name] = PSTACK[:2] + (PSTACK[2].format(name),)

# Files whose upstream path is not <upstream folder>/<same relative path>.
RENAMED = {("no-comments", "COMMENT-SICKO.md"): "pstack/agents/comment-sicko.md"}

LICENSES = {
    "cursor-plugins-pstack.txt": (PSTACK[0], PSTACK[1], "pstack/LICENSE"),
    "mattpocock-skills.txt": (MATT[0], MATT[1], "LICENSE"),
}

NOTES = "\n## Kiro Crew notes"


def fetch(repo: str, commit: str, path: str) -> str | None:
    url = f"https://raw.githubusercontent.com/{repo}/{commit}/{path}"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return r.read().decode("utf-8")
    except Exception:
        return None


def changed_lines(a: str, b: str) -> int:
    return sum(
        1
        for line in difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm="", n=0)
        if line[:1] in "+-" and line[:3] not in ("+++", "---")
    )


def check_skill(root: pathlib.Path, name: str) -> str:
    repo, commit, updir = SKILLS[name]
    folder = root / "skills" / "deps" / name
    if not folder.is_dir():
        return f"{name}: fetch failed (no folder {folder})"
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    jobs = []
    for p in files:
        rel = p.relative_to(folder).as_posix()
        jobs.append((rel, p, RENAMED.get((name, rel), f"{updir}/{rel}")))
    with ThreadPoolExecutor(max_workers=8) as pool:
        ups = list(pool.map(lambda j: fetch(repo, commit, j[2]), jobs))
    failed, diffs, notes = [], [], False
    for (rel, p, uppath), up in zip(jobs, ups):
        ours = p.read_text(encoding="utf-8")
        if up is None:
            failed.append(uppath)
            continue
        if rel == "SKILL.md" and NOTES in ours:
            notes = True
            ours = ours[: ours.index(NOTES)].rstrip("\n") + "\n"
        if ours != up:
            diffs.append(f"{rel} ({changed_lines(up, ours)} lines)")
    head = f"{name} [{repo}@{commit[:7]} {updir}, {len(files)} files]"
    if failed:
        return f"{head}: fetch failed: {', '.join(failed)}"
    if diffs:
        return f"{head}: differs{' (+ Kiro notes)' if notes else ''}: {'; '.join(diffs)}"
    return f"{head}: {'same body + Kiro notes' if notes else 'same body, no Kiro notes'}"


def main() -> int:
    if len(sys.argv) > 2:
        print(__doc__)
        return 2
    root = pathlib.Path(sys.argv[1] if len(sys.argv) == 2 else pathlib.Path(__file__).resolve().parent.parent).resolve()
    lines = [check_skill(root, n) for n in SKILLS]
    for fname, (repo, commit, path) in LICENSES.items():
        up = fetch(repo, commit, path)
        local = root / "LICENSES" / fname
        if up is None:
            lines.append(f"license {fname}: fetch failed")
        elif not local.is_file():
            lines.append(f"license {fname}: missing locally")
        else:
            same = local.read_text(encoding="utf-8") == up
            lines.append(f"license {fname} vs {repo}@{commit[:7]} {path}: {'same' if same else 'differs'}")
    print("\n".join(lines))
    return 1 if any("fetch failed" in line for line in lines) else 0


if __name__ == "__main__":
    sys.exit(main())

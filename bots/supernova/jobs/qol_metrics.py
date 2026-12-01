"""Supernova weekly QOL measurements: a no-model script job.

Measures the five QOL checks of playbooks/qol.md and writes signals/qol.json
plus runs/qol/<date>.md. The bot's weekly report turns the numbers into at
most 3 fix ideas; this job only measures. Always reports (once a week).

  Q1 build time     gh run list: median minutes, last 15 runs vs the 15 before
  Q2 flaky tests    gh run list: commits whose runs both failed and passed
                    git log: "flaky" / "retry" / "re-run" commits in 30 days
  Q3 repeat review  gh api pulls/comments: the same opening words 3+ times
  Q4 setup steps    README: numbered steps and shell lines under a setup heading
  Q5 slow reviews   gh pr list merged: median hours to the first review

ctx.message: JSON or k=v. Keys: workspace (required), repo, gh, dry=1.
"""
from kbjob import *  # kirobot:inline

CHECK = "qol"
_SETUP_HEAD = _re.compile(r"^#+\s*(setup|set up|getting started|install|installation|quick ?start|development)\b", _re.I | _re.M)


def _median(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    mid = len(xs) // 2
    return round(xs[mid] if len(xs) % 2 else (xs[mid - 1] + xs[mid]) / 2, 1)


def _minutes(run):
    a, b = kb_parse_time(run.get("createdAt")), kb_parse_time(run.get("updatedAt"))
    return (b - a).total_seconds() / 60 if a and b else None


def _setup_steps(repo):
    for name in ("README.md", "readme.md", "README.rst", "CONTRIBUTING.md"):
        p = _Path(repo) / name
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        m = _SETUP_HEAD.search(text)
        if not m:
            continue
        rest = text[m.end():]
        nxt = _re.search(r"^#{1,2}\s", rest, _re.M)
        sec = rest[: nxt.start()] if nxt else rest
        numbered = len(_re.findall(r"^\s*\d+[.)]\s", sec, _re.M))
        shell = len(_re.findall(r"^\s*(\$ |npm |pip |make |cargo |go |python|brew |apt|docker |\./)", sec, _re.M))
        return {"file": name, "numbered_steps": numbered, "shell_lines": shell}
    return {"file": None, "numbered_steps": None, "shell_lines": None}


def measure(repo, cfg, now):
    m = {"repo": _Path(repo).name}
    log = kb_git(repo, "log", "--since=30.days", "--format=%s") or ""
    m["flaky_commits_30d"] = len(_re.findall(r"flak|retry|re-?run|intermittent", log, _re.I))
    m["revert_commits_30d"] = len(_re.findall(r"^revert", log, _re.I | _re.M))
    m["setup"] = _setup_steps(repo)
    if not cfg.get("gh"):
        m["gh"] = "off"
        return m
    runs = kb_gh_json(repo, ["run", "list", "--limit", "30", "--json", "createdAt,updatedAt,conclusion,headSha"]) or []
    mins = [_minutes(r) for r in runs if r.get("conclusion") in ("success", "failure")]
    m["build_minutes_recent"] = _median(mins[:15])
    m["build_minutes_before"] = _median(mins[15:30])
    by_sha = {}
    for r in runs:
        by_sha.setdefault(r.get("headSha"), set()).add(r.get("conclusion"))
    m["flaky_commits_ci"] = sum(1 for s in by_sha.values() if {"success", "failure"} <= s)
    comments = kb_gh_json(repo, ["api", "repos/{owner}/{repo}/pulls/comments?per_page=100&sort=created&direction=desc"]) or []
    heads = {}
    for c in comments if isinstance(comments, list) else []:
        words = _re.findall(r"[a-z0-9']+", str(c.get("body") or "").lower())[:6]
        if len(words) >= 3:
            k = " ".join(words)
            heads[k] = heads.get(k, 0) + 1
    m["repeat_review_comments"] = sorted(([k, n] for k, n in heads.items() if n >= 3), key=lambda x: -x[1])[:5]
    merged = kb_gh_json(repo, ["pr", "list", "--state", "merged", "--limit", "30", "--json", "createdAt,reviews"]) or []
    waits = []
    for pr in merged:
        made = kb_parse_time(pr.get("createdAt"))
        firsts = [kb_parse_time(r.get("submittedAt")) for r in pr.get("reviews") or []]
        firsts = [t for t in firsts if t]
        if made and firsts:
            waits.append((min(firsts) - made).total_seconds() / 3600)
    m["first_review_hours_median"] = _median(waits)
    return m


def run(ctx):
    opts = kb_opts(ctx, {})
    ws = kb_workspace(opts)
    cfg = kb_project(ws, opts)
    now = kb_now()
    if not cfg.get("repos"):
        kb_finish(ctx, opts, None, CHECK, "qol: no repo yet. The bot writes project/config.json during setup.", False)
    results = [measure(r, cfg, now) for r in cfg["repos"]]
    lines = [f"QOL NUMBERS {now.strftime('%Y-%m-%d')}"]
    for m in results:
        s = m["setup"]
        lines.append(
            f"- {m['repo']}: build {m.get('build_minutes_recent', '-')} min (before {m.get('build_minutes_before', '-')}), "
            f"flaky CI {m.get('flaky_commits_ci', '-')}, flaky commits {m['flaky_commits_30d']}, "
            f"repeat comments {len(m.get('repeat_review_comments') or [])}, setup steps {s['numbered_steps']}, "
            f"first review {m.get('first_review_hours_median', '-')} h")
    text = "\n".join(lines)
    if ws is not None and not opts["dry"]:
        kb_write_json(ws / "signals" / "qol.json", {"generated_at": kb_iso(now), "repos": results})
    kb_finish(ctx, opts, ws, CHECK, text, True)

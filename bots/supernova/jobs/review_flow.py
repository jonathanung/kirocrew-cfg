"""Supernova weekday review-flow check: a no-model script job.

Counts pull requests by state (never lists them): draft, waiting on review,
changes requested, approved, stalled (no update 3+ days), merged in 7 days and
the median days a merged one stayed open. Uses `gh` when the project turned it
on, else local git (branches in flight, merges in 7 days). Writes
signals/review-flow.json and runs/review-flow/<date>.md. Reports only when the
stalled count rose since the last run.

ctx.message: JSON or k=v. Keys: workspace (required), repo, gh, dry=1.
"""
from kbjob import *  # kirobot:inline

CHECK = "review-flow"


def _median(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    mid = len(xs) // 2
    return round(xs[mid] if len(xs) % 2 else (xs[mid - 1] + xs[mid]) / 2, 1)


def _gh_counts(repo, now):
    open_prs = kb_gh_json(repo, ["pr", "list", "--state", "open", "--limit", "200", "--json",
                                 "isDraft,reviewDecision,updatedAt"])
    if open_prs is None:
        return None
    c = {"draft": 0, "waiting_review": 0, "changes_requested": 0, "approved": 0, "stalled": 0}
    for pr in open_prs:
        d = (pr.get("reviewDecision") or "").upper()
        if pr.get("isDraft"):
            c["draft"] += 1
        elif d == "CHANGES_REQUESTED":
            c["changes_requested"] += 1
        elif d == "APPROVED":
            c["approved"] += 1
        else:
            c["waiting_review"] += 1
        if not pr.get("isDraft") and (kb_age_days(pr.get("updatedAt"), now) or 0) >= 3:
            c["stalled"] += 1
    since = (now - _dt.timedelta(days=7)).strftime("%Y-%m-%d")
    merged = kb_gh_json(repo, ["pr", "list", "--state", "merged", "--limit", "200", "--search", f"merged:>={since}",
                               "--json", "createdAt,mergedAt"]) or []
    c["merged_7d"] = len(merged)
    c["median_days_open"] = _median([
        (kb_parse_time(m.get("mergedAt")) - kb_parse_time(m.get("createdAt"))).total_seconds() / 86400
        for m in merged if kb_parse_time(m.get("mergedAt")) and kb_parse_time(m.get("createdAt"))])
    return c


def _git_counts(repo, cfg, now):
    base = kb_default_branch(repo, cfg)
    c = {"in_flight": 0, "stalled": 0}
    refs = kb_git(repo, "for-each-ref", "refs/heads", "--format=%(refname:short)|%(committerdate:iso-strict)") or ""
    for line in refs.splitlines():
        name, _, when = line.partition("|")
        if not name or name == base:
            continue
        ahead = kb_git(repo, "rev-list", "--count", f"{base}..{name}")
        if ahead and ahead.strip().isdigit() and int(ahead.strip()) > 0:
            c["in_flight"] += 1
            if (kb_age_days(when, now) or 0) >= 3:
                c["stalled"] += 1
    merges = kb_git(repo, "log", base, "--first-parent", "--since=7.days", "--format=%H") or ""
    c["merged_7d"] = len([x for x in merges.splitlines() if x.strip()])
    return c


def run(ctx):
    opts = kb_opts(ctx, {})
    ws = kb_workspace(opts)
    cfg = kb_project(ws, opts)
    now = kb_now()
    if not cfg.get("repos"):
        kb_finish(ctx, opts, None, CHECK, "review-flow: no repo yet. The bot writes project/config.json during setup.", False)
    per_repo = {}
    for repo in cfg["repos"]:
        counts = _gh_counts(repo, now) if cfg.get("gh") else None
        source = "gh"
        if counts is None:
            counts, source = _git_counts(repo, cfg, now), "git"
        per_repo[_Path(repo).name] = {"source": source, **counts}
    total_stalled = sum(v.get("stalled", 0) for v in per_repo.values())
    last = kb_read_json(ws / "state" / "review-flow.json", {}) if ws else {}
    rose = total_stalled > int(last.get("stalled", 0))
    lines = [f"REVIEW FLOW {now.strftime('%Y-%m-%d')}: stalled {total_stalled} (was {last.get('stalled', 'unknown')})"]
    for name, v in per_repo.items():
        nums = ", ".join(f"{k} {v[k]}" for k in v if k != "source" and v[k] is not None)
        lines.append(f"- {name} ({v['source']}): {nums}")
    text = "\n".join(lines)
    if ws is not None and not opts["dry"]:
        kb_write_json(ws / "signals" / "review-flow.json", {"generated_at": kb_iso(now), "repos": per_repo, "stalled": total_stalled})
        kb_write_json(ws / "state" / "review-flow.json", {"stalled": total_stalled, "at": kb_iso(now)})
    kb_finish(ctx, opts, ws, CHECK, text, rose)

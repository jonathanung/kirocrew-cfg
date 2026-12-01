"""Supernova daily action-item digest: a no-model script job.

Scores open asks by playbooks/action-items.md (rules A1-A10) from the local
repo (git) and, when the project turned it on, the public `gh` CLI. Writes
signals/action-items.json and runs/action-digest/<date>.md in the bot's
workspace. Reports the top 5 only when the set of items changed; else silent.

ctx.message: JSON or k=v. Keys: workspace (required), repo, gh, dry=1.
"""
from kbjob import *  # kirobot:inline

CHECK = "action-digest"


def _gh_items(repo, cfg, now):
    items = []
    if not cfg.get("gh"):
        return items
    mine = kb_gh_json(repo, ["pr", "list", "--author", "@me", "--state", "open", "--limit", "50", "--json",
                             "number,title,url,createdAt,updatedAt,isDraft,reviewDecision,statusCheckRollup"]) or []
    for pr in mine:
        checks = pr.get("statusCheckRollup") or []
        bad = [c for c in checks if str(c.get("conclusion") or c.get("state") or "").upper() in ("FAILURE", "ERROR", "TIMED_OUT")]
        if bad:
            items.append(("A1", f"#{pr['number']}", 5, f"Your PR #{pr['number']} has {len(bad)} failing check(s): {pr['title']}", 0, pr.get("url")))
        upd = kb_age_days(pr.get("updatedAt"), now) or 0
        made = kb_age_days(pr.get("createdAt"), now) or 0
        decision = (pr.get("reviewDecision") or "").upper()
        if decision == "CHANGES_REQUESTED" and upd >= 2:
            items.append(("A4", f"#{pr['number']}", 4 + (upd >= 4), f"Review comments on your PR #{pr['number']} wait on you ({upd:.0f} d): {pr['title']}", upd, pr.get("url")))
        elif not pr.get("isDraft") and decision in ("", "REVIEW_REQUIRED") and made >= 3:
            items.append(("A5", f"#{pr['number']}", 3 + (made >= 6), f"Your PR #{pr['number']} waits on a reviewer ({made:.0f} d): {pr['title']}", made, pr.get("url")))
    asked = kb_gh_json(repo, ["pr", "list", "--search", "review-requested:@me", "--state", "open", "--limit", "50",
                              "--json", "number,title,url,createdAt"]) or []
    for pr in asked:
        age = kb_age_days(pr.get("createdAt"), now) or 0
        if age >= 3:
            items.append(("A3", f"#{pr['number']}", min(6, 4 + int(age // 3) - 1), f"PR #{pr['number']} waits on your review ({age:.0f} d): {pr['title']}", age, pr.get("url")))
    branch = kb_default_branch(repo, cfg)
    runs = kb_gh_json(repo, ["run", "list", "--branch", branch, "--limit", "1", "--json", "conclusion,status,displayTitle,url,createdAt"]) or []
    if runs and str(runs[0].get("conclusion") or "").lower() == "failure":
        items.append(("A2", branch, 5, f"The {branch} build is failing: {runs[0].get('displayTitle', '')}", kb_age_days(runs[0].get("createdAt"), now) or 0, runs[0].get("url")))
    loose = kb_gh_json(repo, ["issue", "list", "--state", "open", "--search", "no:assignee", "--limit", "100", "--json", "number,title,url,createdAt"]) or []
    for it in loose:
        age = kb_age_days(it.get("createdAt"), now) or 0
        if age >= 7:
            items.append(("A6", f"#{it['number']}", 2 + (age >= 14), f"Issue #{it['number']} has no owner ({age:.0f} d): {it['title']}", age, it.get("url")))
    held = kb_gh_json(repo, ["issue", "list", "--state", "open", "--assignee", "@me", "--limit", "100", "--json", "number,title,url,updatedAt"]) or []
    for it in held:
        age = kb_age_days(it.get("updatedAt"), now) or 0
        if age >= 14:
            items.append(("A7", f"#{it['number']}", 2 + (age >= 28), f"Your issue #{it['number']} has not moved in {age:.0f} d: {it['title']}", age, it.get("url")))
    return items


def _git_items(repo, now):
    items = []
    refs = kb_git(repo, "for-each-ref", "refs/heads", "--format=%(refname:short)|%(upstream:short)|%(committerdate:iso-strict)") or ""
    for line in refs.splitlines():
        parts = line.split("|")
        if len(parts) != 3:
            continue
        name, upstream, when = parts
        age = kb_age_days(when, now) or 0
        if upstream:
            ahead = kb_git(repo, "rev-list", "--count", f"{upstream}..{name}")
            n = int(ahead.strip()) if ahead and ahead.strip().isdigit() else 0
            if n and age >= 2:
                items.append(("A8", f"{name}", 3 + (age >= 4), f"{n} local commit(s) on {name} not pushed ({age:.0f} d)", age, None))
        elif age >= 3:
            items.append(("A9", f"{name}", 2, f"Branch {name} has no upstream ({age:.0f} d since its last commit)", age, None))
    status = kb_git(repo, "status", "--porcelain") or ""
    newest = None
    for line in status.splitlines():
        p = _Path(repo) / line[3:].strip().split(" -> ")[-1]
        try:
            m = p.stat().st_mtime
        except OSError:
            continue
        newest = m if newest is None or m > newest else newest
    if newest is not None:
        age = round((now.timestamp() - newest) / 86400, 1)
        if age >= 1:
            items.append(("A10", "worktree", 1, f"Uncommitted changes, untouched for {age:.0f} d", age, None))
    return items


def run(ctx):
    opts = kb_opts(ctx, {})
    ws = kb_workspace(opts)
    cfg = kb_project(ws, opts)
    now = kb_now()
    if not cfg.get("repos"):
        kb_finish(ctx, opts, None, CHECK, "action-digest: no repo yet. The bot writes project/config.json during setup.", False)
    rows = []
    for repo in cfg["repos"]:
        label = _Path(repo).name
        for rule, key, score, text, age, url in _git_items(repo, now) + _gh_items(repo, cfg, now):
            row = {"id": f"{rule}:{label}:{key}", "rule": rule, "score": int(score), "text": text,
                   "age_days": age, "source": "gh" if rule in ("A1", "A2", "A3", "A4", "A5", "A6", "A7") else "git",
                   "repo": label}
            if url:
                row["url"] = url
            rows.append(row)
    rows.sort(key=lambda r: (-r["score"], -(r["age_days"] or 0)))
    state_path = ws / "state" / "action-digest.json" if ws else None
    seen = set(kb_read_json(state_path, {}).get("ids", [])) if state_path else set()
    ids = [r["id"] for r in rows]
    changed = set(ids) != seen
    top = rows[:5]
    lines = [f"ACTION ITEMS {now.strftime('%Y-%m-%d')}: {len(rows)} open, top {len(top)}"]
    lines += [f"{i}. [{r['score']}] {r['text']}" for i, r in enumerate(top, 1)] or ["none"]
    if not cfg.get("gh"):
        lines.append("(gh is off: review and issue rules A1-A7 were not checked)")
    text = "\n".join(lines)
    if ws is not None and not opts["dry"]:
        kb_write_json(ws / "signals" / "action-items.json", {"generated_at": kb_iso(now), "count": len(rows), "items": rows[:50]})
        kb_write_json(state_path, {"ids": ids, "at": kb_iso(now)})
    kb_finish(ctx, opts, ws, CHECK, text, changed and bool(rows))

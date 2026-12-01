"""Supernova weekly stale-issue check: a no-model script job.

With the public `gh` CLI turned on for the project, counts open issues that
have not moved in 30+ days, have no owner after 7 days, or have no label after
7 days. Writes signals/stale-issues.json and runs/stale-issues/<date>.md.
Reports only when an issue newly went stale. Without gh it skips quietly:
local git has no issues.

ctx.message: JSON or k=v. Keys: workspace (required), repo, gh, dry=1,
stale_days (default 30).
"""
from kbjob import *  # kirobot:inline

CHECK = "stale-issues"


def run(ctx):
    opts = kb_opts(ctx, {"stale_days": 30})
    ws = kb_workspace(opts)
    cfg = kb_project(ws, opts)
    now = kb_now()
    if not cfg.get("repos"):
        kb_finish(ctx, opts, None, CHECK, "stale-issues: no repo yet. The bot writes project/config.json during setup.", False)
    if not cfg.get("gh"):
        kb_finish(ctx, opts, None, CHECK, "stale-issues: gh is off for this project, so there is nothing to check.", False)
    limit = float(opts.get("stale_days") or 30)
    stale, loose, unlabeled, failed = [], 0, 0, []
    for repo in cfg["repos"]:
        name = _Path(repo).name
        issues = kb_gh_json(repo, ["issue", "list", "--state", "open", "--limit", "300", "--json",
                                   "number,title,updatedAt,createdAt,assignees,labels"])
        if issues is None:
            failed.append(name)
            continue
        for it in issues:
            made = kb_age_days(it.get("createdAt"), now) or 0
            if (kb_age_days(it.get("updatedAt"), now) or 0) >= limit:
                stale.append({"id": f"{name}#{it['number']}", "title": str(it.get("title", ""))[:120]})
            if made >= 7 and not it.get("assignees"):
                loose += 1
            if made >= 7 and not it.get("labels"):
                unlabeled += 1
    seen = set(kb_read_json(ws / "state" / "stale-issues.json", {}).get("ids", [])) if ws else set()
    new = [s for s in stale if s["id"] not in seen]
    lines = [f"STALE ISSUES {now.strftime('%Y-%m-%d')}: {len(stale)} stale ({len(new)} new), "
             f"{loose} with no owner, {unlabeled} with no label"]
    lines += [f"- {s['id']}: {s['title']}" for s in new[:10]]
    if failed:
        lines.append("gh failed for: " + ", ".join(failed))
    text = "\n".join(lines)
    if ws is not None and not opts["dry"]:
        kb_write_json(ws / "signals" / "stale-issues.json", {"generated_at": kb_iso(now), "stale": stale[:100],
                                                            "no_owner": loose, "no_label": unlabeled})
        kb_write_json(ws / "state" / "stale-issues.json", {"ids": [s["id"] for s in stale], "at": kb_iso(now)})
    kb_finish(ctx, opts, ws, CHECK, text, bool(new) or bool(failed))

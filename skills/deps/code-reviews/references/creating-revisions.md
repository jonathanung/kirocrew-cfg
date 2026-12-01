# Creating PR Revisions

## Overview
Complete workflow for making changes and pushing a new revision to an existing pull request with git and `gh`.

## Preconditions

Before pushing a revision, confirm:
- **The PR is not merged or closed.** A merged PR cannot take new revisions. If the user wants to continue the work, create a new PR from a new branch instead (see [Creating Reviews](creating-reviews.md)). Check with `gh pr view <number> --json state`; if it is `MERGED` or `CLOSED`, open a new PR.
- **The local branch is the PR's head branch.** Compare `git branch --show-current` with `gh pr view <number> --json headRefName`. Pushing from another branch updates a different PR, or none.
- **The user wants a revision, not a new PR.** If the user explicitly asks for a *new* PR, do not push to this PR's branch; start a new branch (see [Creating Reviews](creating-reviews.md)).

> **Push only to the PR's own branch, by name.** `git push origin <branch>`; never push to a protected branch.

## Prerequisites

### If You Already Have the Code Locally
If you already have the PR branch checked out, skip to [Make Changes](#make-changes).

### If You Need to Pull the PR First
Use `gh pr checkout` to fetch a PR's head branch and switch to it (for example, if you are creating a new revision of someone else's PR or if you are working on a different host):

```bash
gh repo clone <owner>/<repo> && cd <repo>
gh pr checkout 123
```

This checks out the PR's branch with its upstream set, so you can make changes immediately. To keep your current checkout untouched, use a separate worktree:
```bash
git worktree add --detach ../pr-123 && cd ../pr-123 && gh pr checkout 123
```

## Make Changes

### Sync Before Starting
Before making changes for a new revision, check whether your branch is behind, especially if time has passed since the last revision.

**Check the dependency lock file:**
```bash
git fetch origin
git diff --stat HEAD origin/main -- package-lock.json
```
Use the project's own lock file name. If the base branch has a newer lock file, inform the user and recommend rebasing and reinstalling dependencies with the project's own install command.

**Check git branch:**
```bash
git fetch origin
git log HEAD..origin/main --oneline
```
If there are upstream commits, inform the user and recommend `git rebase origin/main`. Run the check in each repository that has a PR in this change.

**If either is behind**, explain what's stale and recommend syncing. Syncing avoids merge conflicts and out-of-order commits that block merging.

Edit files as needed, then build and test with the project's own command, for example:
```bash
make test
```

## Commit Changes

Changes **MUST** be committed before they can be included in the next PR revision.

**Before choosing commit strategy:**
- If the existing commit was authored by someone else, **strongly recommend a new commit** to preserve authorship. Amending would rewrite it and misrepresent who did the original work. Confirm with the user before proceeding.
- If uncertain about amending vs. new commit, **ASK THE USER** which approach they prefer
  - Explain the implications of each option (an amend needs `git push --force-with-lease`, and reviewers lose the "changes since last review" view)
  - Let the user decide based on their workflow preferences
- **Note:** Amending is safe on your own feature branch (push it with `git push --force-with-lease origin <branch>`) but should **never** be used on `main` or other protected branches where force pushes are not allowed

### Handling Issue and PR References
When amending a commit whose message references an issue or PR (for example a `Fixes #45` line):

- **Revising the same PR** that the reference belongs to → keep the line as-is
- **Opening a new/different PR** → remove or update the line so the commit doesn't point at the wrong issue or PR

**Before amending, read the existing message:**
```bash
git log -1 --format=%B
```

## Publish New Revision

### Single Package PR
```bash
git push origin my-branch
gh pr view 123 --web
```

### Multi-Package PR
You **MUST** push a revision in **every** repository whose PR is part of this change, as the user intends it. The list should match what you and the user have been working on, not every repository with local edits. Each repository has its own PR and branch:
```bash
git -C ../service-a push origin my-branch
git -C ../service-b push origin my-branch
```

To see every open PR of yours in a repository:
```bash
gh pr list --repo my-org/service-a --author "@me"
```

### Scoping Commits When the Branch Has Extra Commits
If your branch carries commits belonging to another PR (for example a stacked change underneath yours), **do not squash them together**. Change the PR's base or the branch so the revision contains only the intended commit(s):
```bash
# Base the PR on the branch that holds the lower commit
gh pr edit 123 --base feature-part-1

# Or rebuild the branch with only the tip commit, then push it
git switch -c fix-only origin/main && git cherry-pick my-branch
```
If the underlying commit is a separate open PR that yours depends on, base on its branch (see [Creating Reviews](creating-reviews.md#stacked-prs-pr-dependencies)).

### Optional: Update PR Description
A `git push` **keeps the existing PR description**, including any description the user customized on the PR page. Do **not** run `gh pr edit --body` on a routine revision, or you will overwrite that text. Only change it when the user explicitly asks:
```bash
gh pr edit 123 --body "Updated description with additional context"
```

### Optional: Link Additional Issues
```bash
gh pr edit 123 --body-file body.md   # body.md adds a line such as "Fixes #45"
```

## Draft Revision Behavior

PRs are opened in **draft mode** (`--draft`). This affects what a push does:

- If the PR is a **draft**: `git push origin <branch>` adds commits and reviewers are not notified. The PR number stays the same.
- If the PR is **ready for review**: `git push origin <branch>` adds a new revision that requested reviewers see as changes since their last review.

### Determining What Happened from `gh` Output

`gh pr view` reports the PR's current head commit:
```
gh pr view <number> --json headRefOid,isDraft,url
```

Compare `headRefOid` with `git rev-parse HEAD`:
- **Same commit** → your latest push is the current revision.
- **Different commit** → the push did not land, or someone else pushed; fetch and check `git log`.

### Example: Multiple Revisions

1. `git push origin my-branch` → adds commits to draft PR #123
2. `git push origin my-branch` → adds commits to draft PR #123 again
3. *(`gh pr ready 123` is run)*
4. `git push origin my-branch` → new revision on #123, shown to reviewers as new changes

## PR Update Commands

| Command | Purpose |
|---------|---------|
| `git push origin <branch>` | Update existing PR with new commits |
| `git push --force-with-lease origin <branch>` | Update existing PR after an amend or rebase |
| `gh pr view <number> --web` | Open the PR in browser |
| `gh pr list --author "@me"` | List your open PRs |
| `gh pr edit <number> --base <branch>` | Change the base branch |
| `gh pr edit <number> --body "text"` | Update PR description (only when the user asks) |
| `gh pr edit <number> --add-label <label>` | Add labels |
| `gh pr edit <number> --add-reviewer user1,user2` | Add more reviewers |

> A PR is updated by pushing to its head branch; metadata changes go through `gh pr edit`. There is **no** `gh pr update` command or `--revision` flag. Do not invent flags. Run `gh pr edit --help` if unsure.

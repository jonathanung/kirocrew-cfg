# Creating New Code Reviews

## Overview
Complete workflow for creating new pull requests with git and the GitHub CLI `gh`. This covers the entire process from staging local changes to opening the PR in the code review tool.

## Pre-Review Workflow

### Sync Before Creating
Before creating a PR, check whether your branch and dependencies are behind and recommend a plan if so.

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
If there are upstream commits, inform the user and recommend `git rebase origin/main`. Run the check in each repository you plan to open a PR in.

**If either is behind**, explain what's stale and let the user decide whether to sync. Syncing avoids merge conflicts and out-of-order commits that block merging, but the user may have reasons to stay on the current state.

You **MUST** ensure changes are committed before creating any pull request.

> **Push your feature branch, by name.** `gh pr create` needs the head branch on the remote. Push it with `git push -u origin <branch>`. Never push to `main` or another protected branch.

`gh` can be run from **any directory inside the repository**. For another repository, pass `--repo <owner>/<repo>`.

## PR Description

The PR description comes from one of these:
- `gh pr create --fill` builds the title and body from the commit messages.
- `gh pr create --template <file>` starts the body from a template file, such as the repository's `.github/pull_request_template.md`.

Check whether the repository has a PR template and, if it does, pass it with `--template` (in a non-interactive run `gh` does not pick it for you). When updating an existing PR, a `git push` **keeps the current description**; only `gh pr edit --body` changes it.

**Only pass `--body`/`--body-file` when the user explicitly asks for a custom description.** On an existing PR, `gh pr edit --body` overwrites the template-based or user-customized description. The same applies to `--title`.

```bash
# Standard creation: title and body from the commits
gh pr create --draft --fill

# Custom description (only when the user asks)
gh pr create --draft --title "Fix user validation bug" --body "Detailed description of the change"
```

## PR Creation Commands

### Basic Usage
```bash
# Push the branch, then open a draft PR (title and body from the commits)
git push -u origin my-branch
gh pr create --draft --fill

# Open the new PR in the browser
gh pr view --web

# Custom title/description: only when the user explicitly wants to customize
gh pr create --draft --title "[my-service] Fix user validation bug" --body "Resolves null pointer in user input validation"
```

### Repository Selection
```bash
# Open the PR in the current repository
gh pr create --draft --fill

# Open the PR in another repository you have cloned
gh pr create --draft --fill --repo my-org/service-a

# A change across repositories: one PR in each, linked in each body
gh pr create --draft --fill --repo my-org/service-b --body "Part of a change with my-org/service-a#12"

# Leave a repository out: do not open a PR there
gh pr list --repo my-org/test-utils --author "@me"
```

### Commit Range Options
By default a PR contains every commit on the head branch that is not yet on the base branch. Use these options to narrow the range:
```bash
# Review only the latest commit: new branch from the base, then cherry-pick the tip
git switch -c fix-only origin/main
git cherry-pick my-branch

# Review a specific commit range (exclusive-start..inclusive-end)
git cherry-pick efb4b3e..d6a7800

# Review every commit after a branch: use it as the base
gh pr create --draft --fill --base feature-part-1
```

- `--base <branch>` sets the *base* of the PR: only commits **after** that branch up to the head are included.
- `git cherry-pick <start>..<end>` copies an explicit range onto a clean branch.
- Check the result with `git log --oneline origin/main..HEAD` before you push.

> **`--base` vs `--head`: they are different things:**
> - `--head` selects **which branch's commits** go into the PR (the branch you pushed; defaults to the current branch).
> - `--base` selects **where the PR will merge** (the target branch on the remote).
> Setting one does not change the other.

### Selecting Commits When the Branch Has Extra (Stacked) Commits
Sometimes your branch carries commits that belong to a **different** PR, for example a stacked change that is already under review, or leftover commits from an earlier PR. In that situation:

- **Do NOT squash** the unrelated commits together. Squashing merges another PR's work into yours and rewrites history.
- **Narrow the commit set** so the PR holds only the commit(s) you intend to review:
  ```bash
  # Base the PR on the branch that holds the lower commit
  gh pr create --draft --fill --base feature-part-1

  # Or build a clean branch with only the tip commit
  git switch -c fix-only origin/main && git cherry-pick my-branch
  ```
- If the lower commit is itself an open PR that yours depends on, base on its branch (see Stacked PRs below) so the dependency is tracked.

### Additional Options
```bash
# Request reviewers
gh pr create --draft --fill --reviewer user1,user2

# Link an issue (a closing keyword in the body)
gh pr create --draft --fill --body "Fixes #45"

# Apply labels (comma-separated)
gh pr create --draft --fill --label payments
gh pr create --draft --fill --label auth,migration

# Specify the base branch
gh pr create --draft --fill --base feature-branch

# Create a new base branch on the remote from main, then target it
git push origin origin/main:refs/heads/new-feature
gh pr create --draft --fill --base new-feature
```

## Creating a New PR vs. Updating an Existing One

When the user asks for a **new** PR, create one. Do not push onto an unrelated existing PR's branch.

- **Fresh change, no PR yet** → push the branch, then `gh pr create --draft`
- **User explicitly wants a new PR but the current branch already has a PR** (open, merged or closed; check with `gh pr view --json number,state`) → start a new branch and open a new PR there:
  ```bash
  git switch -c my-branch-v2 && git push -u origin my-branch-v2 && gh pr create --draft --fill
  ```
- **User wants to revise a specific existing PR** → push to that PR's branch (see [Creating Revisions](creating-revisions.md)).

If you are unsure whether the user wants a new PR or a revision, ask before pushing.

## Stacked PRs (PR Dependencies)

Stack PRs when later changes build on earlier ones but each step should be reviewed independently. Common cases:
- A refactor followed by the feature that uses it
- Incremental commits in a single repository, each meaningful on its own
- A shared library change followed by a consumer change

### Creating a Stacked PR
Use `--base` with the upstream PR's branch on the downstream PR:
```bash
# Single upstream dependency
gh pr create --draft --title "[my-service] Add feature (part 2)" --base feature-part-1 --body "Depends on #123"

# Multiple upstream dependencies: base on the nearest, list all in the body
gh pr create --draft --title "[my-service] Final integration" --base feature-part-2 --body "Depends on #123 and #456"
```

### How Dependencies Work
- The upstream PR's branch **must be on the remote**: you cannot base a PR on a branch that was never pushed
- The downstream PR **cannot merge into the main branch** while its base is the upstream branch; it merges after the upstream ships and the base is changed
- Auto-merge (`gh pr merge --auto`) still waits for required reviews and checks on the downstream PR
- If an upstream PR is closed without merging, retarget the downstream PR with `gh pr edit <number> --base main` and rebase it
- The base can also be changed on the PR page (edit next to the title)

### After an Upstream PR Merges
GitHub can retarget the downstream PR when the upstream branch is deleted, but it does **not** rebase your commits. After the upstream PR merges:
1. Rebase the downstream branch locally: `git fetch origin && git rebase origin/main`
2. Resolve any conflicts
3. Push a new revision: `git push --force-with-lease origin <branch>`, and set the base with `gh pr edit <number> --base main` if it still points at the upstream branch

### Dependency Status
Each upstream dependency shows one of:
- **Open**: upstream PR still open, downstream cannot merge
- **Merged**: upstream PR merged, dependency satisfied
- **Closed**: upstream PR discarded, retarget the downstream PR or update it

## Pre-PR Repository Check

Before running `gh pr create`, you **MUST** determine the scope of changes:

1. **Check which repositories have changes:**
   Run `git status --short` in each repository you worked in (and `git worktree list` if you use worktrees).

2. **Single repository with changes?**
   → `gh pr create --draft --fill`

3. **Multiple repositories with changes?**
   → You **MUST** open one PR in **every** repository that the user intends to be part of this change. The list should match what you and the user have been working on; other repositories with local edits may not be intended for the change. Link each PR in the others' descriptions:
   ```bash
   gh pr create --draft --fill --repo my-org/service-a
   gh pr create --draft --fill --repo my-org/service-b --body "Part of a change with my-org/service-a#12"
   ```

## Draft Revisions

Open PRs in **draft mode** (`--draft`). Draft behavior:

- **First `gh pr create --draft`**: Creates a new draft PR (for example #123).
- **Later pushes while the PR is still a draft**: Add commits to the same PR. The PR number does NOT change and reviewers are not notified.
- **After the PR is marked ready** (`gh pr ready`): Each push is a new revision that requested reviewers see as new changes.

The PR diff changes with every push, draft or not. To keep a past revision for reference, note its head commit (`gh pr view <number> --json headRefOid`).

### Determining Revision State from `gh` Output

`gh pr create` prints the PR URL, of the form:
```
https://github.com/<owner>/<repo>/pull/<number>
```

To see which revision the PR is on, compare the PR's head commit with your local one:
- `gh pr view <number> --json headRefOid,isDraft` shows the head commit and whether it is still a draft.
- If `headRefOid` equals `git rev-parse HEAD`, your latest push is the current revision; if not, push again or pull the newer commits.

### Example Sequence

1. `gh pr create --draft --fill` → creates draft PR #123, prints `.../pull/123`
2. `git push origin my-branch` → adds commits to draft #123
3. `git push origin my-branch` → adds commits to draft #123 again
4. *(User runs `gh pr ready 123`; reviewers are notified)*
5. `git push origin my-branch` → new revision on #123, shown to reviewers as changes since their last review

## Complete Example Workflow

### Single Package Review
```bash
# Standard: title and body from the commits
git push -u origin my-branch
gh pr create --draft --fill

# Only if the user wants a custom title/description:
gh pr create --draft --title "[my-service] Fix null pointer in user validation" --body "Resolves crash on null user input"
```

### Multi-Package Review
```bash
# One PR per repository, linked in each description
gh pr create --draft --fill --repo my-org/service-a
gh pr create --draft --fill --repo my-org/service-b --body "Part of a change with my-org/service-a#12"
```

## Branch Sync States

### Understanding Sync Status
- **Up-to-date**: Local contains all remote commits (safe)
- **Ahead**: Local has additional commits (safe for a PR)
- **Behind**: Missing remote commits (potential conflicts)
- **Diverged**: Different commit histories (merge conflicts likely)

## Common Mistakes

### Creating PR Without Commits
**Problem:** Running `gh pr create` with unstaged or uncommitted changes
**Fix:** Ensure applicable changes in scope of the PR are committed and pushed before running `gh pr create`

### Running `git push`
**Problem:** A bare `git push`, or a push to `main` or another protected branch
**Fix:** Name the feature branch every time: `git push -u origin <branch>`

### Overwriting the Description
**Problem:** Passing `--body`/`--title` to `gh pr edit` on every update, clobbering the template-based or user-customized text
**Fix:** Omit them unless the user explicitly asks to customize the title or description

### Squashing Stacked/Leftover Commits
**Problem:** Squashing commits that belong to another PR into the new PR
**Fix:** Narrow the commit set (`--base` on the other PR's branch, or a clean branch with `git cherry-pick`) to include only the intended commit(s)

### Not Testing Before PR
**Problem:** Creating a PR without verifying changes work
**Fix:** Always run the project's own build and test command before creating the PR

### Wrong Repository Selection
**Problem:** Opening PRs in unrelated repositories or missing related ones
**Fix:** Carefully consider which repositories are affected by your changes

## Troubleshooting

### PR Creation Fails
1. **Check git status**: Ensure all changes are committed and the branch is pushed
2. **Verify repository**: Confirm you're in the correct repository (`gh repo view`)
3. **Check permissions**: Ensure you are signed in (`gh auth status`) and can push to the repository
4. **Review command**: Use `gh pr create --help` to verify syntax

### PR Not Created: Branch Not on the Remote
When the branch was never pushed, a non-interactive `gh pr create` stops with a message like:
```
aborted: you must first push the current branch to a remote, or use the --head flag
```
This means the remote has no copy of your branch, so there is nothing to open a PR from. **You MUST surface this to the user**; do not treat the run as successful. To fix:
```bash
# Push the branch and set its upstream.
# Pick the base from the branch you started on (main, or a release branch); do NOT assume main.
git push -u origin <branch>
# Open the PR against the intended base
gh pr create --draft --fill --base <base-branch>
```
Substitute the correct base branch (for example `main`) for the repository.

---
name: code-reviews
description: Pull request code reviews with the GitHub CLI (gh) as the example. Use when creating or revising PRs, addressing feedback, reviewing code, or hitting gh or git errors during review.
version: 1.0.0
tags:
- skill
- code-review
- gh-cli
- pull-request
- pr
---

# Code Reviews

## Overview
A pull request (PR) is how a change is proposed, reviewed and merged in a hosted git repository. This skill covers working with PRs through the GitHub CLI `gh` and plain `git`, the code review workflow, and changes that span more than one repository (one PR per repository, linked to each other).

## Usage
Use this skill when:
- Creating new pull requests with `gh pr create`
- Addressing reviewer feedback on existing PRs
- Reviewing code changes (local changes or a remote PR)
- Encountering `gh` or `git` errors or branch sync issues
- Working on a change that spans more than one repository
- Managing code review workflows in your team

When NOT to use:
- General git operations unrelated to code reviews
- Code review tools with their own CLI that this skill does not cover (map the steps yourself, or use that tool's own guide)

## Core Concepts

### What is a pull request?
A pull request asks to merge one branch (the head branch) into another (the base branch). Key characteristics:
- **One repository per PR**: a PR lives in one repository. A change that spans repositories gets one PR per repository, and each description links the others
- **Multi-commit support**: every commit on the head branch that is not on the base branch is part of the PR
- **Revisions are pushes**: each `git push` to the head branch is a new revision of the PR; the PR page shows the new commits
- **Project build**: CI checks run the project's own build and test command on each push
- **Template support**: a repository can keep a PR description template (for example `.github/pull_request_template.md`); pass it with `gh pr create --template` or write the body yourself
- **Stacked PRs**: a downstream PR uses the upstream PR's branch as its base, so it shows only its own commits until the upstream merges
- **You push the branch**: `gh pr create` opens a PR for a branch that is already on the remote, so push the branch with `git push -u origin <branch>` first

### The gh CLI
The `gh` command-line tool is used to create and manage pull requests:
- **Create PRs**: `gh pr create --draft` opens a new draft PR for the current branch
- **Update PRs**: `git push origin <branch>` adds a revision; `gh pr edit <number>` changes the title, body, base or reviewers
- **Force a new PR**: create a new branch and run `gh pr create` there, even when an older PR exists for similar work. Use it when the user explicitly asks for a *new* PR
- **Multi-repository**: run the same steps in each repository, or pass `--repo <owner>/<repo>` to target another one
- **Commit selection**: the PR contains the commits between `--base` and the head branch; choose the base or build a clean branch to change that set

> **Push only to your own feature branch, and name it.** Never push to `main` or another protected branch. There is no `gh pr update` command; if unsure of syntax, run `gh pr create --help` (or `gh help <command>`) rather than guessing.

### Code Review Workflow
1. **Development** - Make changes in a fresh clone or a git worktree on a feature branch
2. **Staging** - `git add` modified files
3. **Committing** - Create commits with clear messages
4. **Sync Check** - Confirm the branch has a base to merge into and an upstream on the remote, and isn't behind or diverged from the base
5. **PR Creation** - Push the branch and open the PR with `gh pr create --draft`
6. **Review Process** - Address feedback and iterate
7. **Merge** - Complete review and merge changes

## Instructions

### Quick Start
You **MUST** reference these detailed guides when working with specific workflows:

- **[Creating New Reviews](references/creating-reviews.md)** - You **MUST** reference this doc when creating new pull requests, from staging changes to opening the PR
- **[Addressing Feedback](references/addressing-feedback.md)** - You **MUST** reference this doc when handling reviewer comments and responding to reviewers
- **[Creating Revisions](references/creating-revisions.md)** - You **MUST** reference this doc when syncing, committing, and pushing new revisions to existing PRs
- **[Reviewing Code](references/reviewing-code.md)** - You **MUST** reference this doc when providing comprehensive feedback on local changes or remote PRs

### Workspace Overview
**Tool Dependencies:**
- **gh** (GitHub CLI) - Reads and writes PRs, comments, reviews and checks. Confirm it is signed in with `gh auth status`
- **Fallback:** If `gh` is unavailable, use `git status`, `git diff` and `git log` in the repository, and the PR page in the browser for comments

Agents **SHOULD** use `gh` when available for efficient PR work. When unavailable, agents **MUST** use the git fallback approach and say which steps they could not do.

### gh CLI Reference

#### Basic Commands
```bash
gh pr create --draft --fill            # Open a draft PR for the current branch (title and body from the commits)
git push origin my-branch              # Add a new revision to the open PR
gh pr edit 123 --title "New title"     # Change an existing PR
gh pr view 123                         # Show a PR
gh pr create --help                    # Show all available options
```

#### Repository Selection
```bash
gh pr create --draft --fill --repo my-org/service-a   # Open the PR in a named repository
gh pr list --author "@me"                             # List your open PRs in this repository
gh pr status                                          # PRs for the current branch and ones that need you
```

#### Commit Ranges
```bash
gh pr create --draft --fill --base feature-part-1    # Only commits after feature-part-1 are in the PR
git log --oneline origin/main..HEAD                  # See which commits the PR will contain
```

#### Review Options
```bash
gh pr create --title "Title"            # Override the title (only when the user wants a custom title)
gh pr create --body-file body.md        # Set the description from a file (only when the user wants a custom description)
gh pr create --reviewer user1,user2     # Request reviewers
gh pr create --body "Fixes #45"         # Link an issue with a closing keyword in the body
gh pr create --label payments           # Apply comma-separated labels
gh pr view 123 --web                    # Open in browser
gh pr ready 123                         # Mark a draft PR ready for review (publish)
gh pr merge 123 --auto --squash         # Auto merge the PR after required reviews and checks pass
gh pr create --base feature-part-1      # Stack on an upstream PR's branch
```

> Prefer `gh pr create --draft --fill` (or a plain `git push` for an update). The title and body built from the commits, or the repository template, are almost always right. Only pass `--title`/`--body` when the user explicitly asks to customize them.

> Do **not** run `gh pr ready` unless the user explicitly requests it. Open PRs as drafts, giving the author a chance to read the diff, let CI checks run, and iterate before reviewers are notified. Marking work ready too early sends premature notifications on unfinished work.

## Supporting Files

### references/creating-reviews.md
Complete workflow for creating new pull requests, including pre-review checks, selecting commits and repositories, and `gh` usage.

### references/addressing-feedback.md
Detailed process for handling reviewer feedback and responding to reviewers.

### references/creating-revisions.md
Complete workflow for syncing, committing, and pushing new revisions to existing PRs, including checking out a PR locally when needed.

### references/reviewing-code.md
Comprehensive code review framework covering six critical dimensions: correctness, performance, security, maintainability, architecture, and testing.

## Quick Reference

| Task | Command | Reference |
|------|---------|-----------|
| Create new PR | `gh pr create --draft --fill` | [Creating Reviews](references/creating-reviews.md) |
| Force a brand-new PR | `git switch -c new-branch` then `gh pr create --draft` | [Creating Reviews](references/creating-reviews.md) |
| Stacked PR | `gh pr create --draft --base feature-part-1` | [Creating Reviews](references/creating-reviews.md) |
| Address feedback | N/A | [Addressing Feedback](references/addressing-feedback.md) |
| Update existing PR | `git push origin my-branch` | [Creating Revisions](references/creating-revisions.md) |
| Review code changes | `gh pr diff 123` | [Reviewing Code](references/reviewing-code.md) |
| Multi-repository change | `gh pr create --repo my-org/service-a` (one PR per repository) | [Creating Reviews](references/creating-reviews.md) |

## Common Patterns

### PR Title Format
This section applies only to values passed to `gh pr create --title` or `gh pr edit --title`. You MUST NOT add `[package]` to a Git commit subject based on this convention. Only use a prefix in a commit when the user or documented repository policy explicitly requires it.

`gh pr create --fill` builds a title from the commits that is almost always right; prefer it. Only set a custom title with `--title` when the user asks. When you do set a custom title, include the repository or package name if the team uses a prefix:
- Single repository: `[package] Summary of changes`
- Part of a multi-repository change: `[package] Summary of changes (1 of N)`

Example:
- PR title: `[my-service] Fix utility class suppression`
- Commit subject: `Fix utility class suppression`

### Creating a New PR vs. Updating an Existing One
- **User asks to create a PR** → push a feature branch and run `gh pr create --draft` (start a new branch if the current one already has a merged or closed PR and the user wants a fresh one). Do **not** push onto an unrelated existing PR's branch.
- **User asks to update/revise a specific PR** → check out its branch (`gh pr checkout <number>`), commit, and `git push`.
- If the current branch already has an open PR but the user explicitly wants a *new* PR, create a new branch from the base and open the PR from there.

### Single Package Review
```bash
git push -u origin my-branch
gh pr create --draft --fill
gh pr view --web
```

### Multi-Package Review
```bash
# One PR per repository; link each PR in the other's description
gh pr create --draft --fill --repo my-org/service-a
gh pr create --draft --fill --repo my-org/service-b --body "Part of a change with my-org/service-a#12"
```

### Stacked PRs (PR Dependencies)
When a large change is split into sequential PRs, base the downstream PR on the upstream PR's branch so it shows only its own commits and cannot merge before the upstream:
```bash
# Create a downstream PR on top of an upstream PR's branch
gh pr create --draft --title "[my-service] Add feature (part 2)" --base feature-part-1 --body "Depends on #123"

# More than one upstream: base on the nearest one and list the rest in the body
gh pr create --draft --title "[my-service] Final integration" --base feature-part-2 --body "Depends on #123 and #456"
```

After the upstream PR merges, rebase the downstream branch onto the base branch locally, point the PR at it, and push a new revision so the commit graph cleanly applies to the base branch.

### Update Existing Review
```bash
# Push a new revision to the PR's branch
git push origin my-branch
gh pr view 123 --web
```

## Common Mistakes

### Not Committing Before PR
**Problem:** Running `gh pr create` with unstaged or uncommitted changes
**Fix:** Agents **MUST** ensure changes are committed and pushed before running `gh pr create`

### Running `git push`
**Problem:** Pushing to `main`, to a protected branch, or with a bare `git push` that targets the wrong branch
**Fix:** Always name your feature branch: `git push origin <branch>`. Never push to a protected branch.

### Inventing `gh` Flags
**Problem:** Guessing commands like `gh pr update`, or a `--revision` flag. Neither exists
**Fix:** Update a PR by pushing to its branch, and change metadata with `gh pr edit`. List PRs with `gh pr list`. Run `gh help <command>` instead of guessing.

### Squashing Stacked Commits
**Problem:** When the branch carries leftover commits from another PR, squashing them into one commit
**Fix:** Change which commits are in the PR instead: base the PR on the other PR's branch (`--base`), or build a clean branch with `git cherry-pick`. Do not squash unrelated commits together. See [Creating Reviews](references/creating-reviews.md).

### Forgetting Multi-Package Context
**Problem:** Not considering impact across related repositories
**Fix:** Agents **MUST** open one PR in each repository the change touches and link them in each description. A PR covers only its own repository; changes in other repositories are left out silently if you forget them.

For detailed guidance on any of these workflows, refer to the specific reference documents linked above.

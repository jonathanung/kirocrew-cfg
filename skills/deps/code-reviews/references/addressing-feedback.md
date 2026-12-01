# Addressing Code Review Feedback

## Overview
Complete workflow for addressing reviewer feedback on pull requests. This covers reading feedback, making appropriate changes, and communicating with reviewers.

## Step 1: Read and Analyze Feedback

### Access the PR with gh
- Open the PR link provided, or read it with `gh pr view <number> --comments` (top-level comments and review summaries)
- Read every inline comment too: `gh api repos/{owner}/{repo}/pulls/<number>/comments` lists review comments with their file, line and `id`
- Identify actionable feedback vs. questions/discussions
- If a URL points at a specific commit, review that commit (for example `github.com/<owner>/<repo>/pull/123/commits/<sha>` is the change as of `<sha>`); `gh pr diff <number>` shows only the latest

### Categorize Feedback Types
- **Must-fix**: Blocking issues that prevent approval
- **Should-fix**: Important improvements that should be addressed
- **Nice-to-have**: Optional suggestions for consideration
- **Questions**: Items requiring clarification or discussion

### Plan Changes Systematically
- Group related feedback items
- Identify files that need modification
- Consider impact on existing tests

## Step 2: Make Changes Locally

### Make Changes to Address Feedback
- Edit files based on reviewer comments
- Add new tests if required
- Update documentation if needed

### Test Changes Thoroughly
```bash
# Build and test with the project's own command, for example:
make test
```

## Step 3: Create a New Revision

See [Creating Revisions](creating-revisions.md) for the complete workflow on committing changes and pushing new revisions.

## Step 4: Communicate with Reviewers

### On the PR
- Reply to specific inline comments explaining how they were addressed: `gh api repos/{owner}/{repo}/pulls/<number>/comments/<comment_id>/replies -f body='Fixed in abc123'`
- Ask for clarification on unclear feedback, or post a top-level note with `gh pr comment <number> --body '...'`
- Acknowledge suggestions that weren't implemented and explain why

### Common Response Patterns
- "✅ Fixed in latest revision"
- "✅ Added as suggested in commit abc123"
- "❓ Could you clarify what you mean by...?"
- "💭 I considered this but chose X because..."

## Complete Example Workflows

### Addressing Multiple Comments
```bash
# 1. Read all feedback
gh pr view 123 --comments
gh api repos/{owner}/{repo}/pulls/123/comments
# 2. Make all changes first
# 3. Commit and push a new revision (see creating-revisions.md)
# 4. Reply to each comment explaining the change
gh api repos/{owner}/{repo}/pulls/123/comments/<comment_id>/replies -f body='Fixed in abc123'
```

## Feedback Response Workflow

1. **Read** - Understand all reviewer feedback
2. **Plan** - Categorize and prioritize changes
3. **Implement** - Make code changes systematically
4. **Test** - Verify changes work correctly
5. **Commit** - Use appropriate git strategy (see [Creating Revisions](creating-revisions.md))
6. **Publish** - Push a new revision to the PR branch (see [Creating Revisions](creating-revisions.md))
7. **Communicate** - Respond to reviewers

## Common Mistakes

### Not Reading All Feedback
**Problem:** Missing comments or addressing only some feedback
**Fix:** Read both `gh pr view --comments` and the inline comments from `gh api .../pulls/<number>/comments` before making changes

### Insufficient Testing
**Problem:** Pushing a revision without testing changes
**Fix:** Always run the project's own build and test command before updating the PR

### Poor Communication
**Problem:** Not responding to reviewers or explaining changes
**Fix:** Reply to comments on the PR explaining how feedback was addressed

### Forgetting to Update PR
**Problem:** Making local commits but not pushing them
**Fix:** Always run `git push origin <branch>` after committing changes

### Vague Commit Messages
**Problem:** Commits like "address feedback" without specifics
**Fix:** Reference specific feedback items and changes made

## Advanced Patterns

### Handling Conflicting Feedback
When reviewers disagree:
1. Acknowledge both perspectives in PR comments
2. Explain your chosen approach and reasoning
3. Mention both reviewers (`@name`) for discussion if needed

### Large Refactoring Feedback
For substantial changes:
1. Consider creating separate commits for different aspects
2. Update the PR description (`gh pr edit <number> --body-file body.md`) to explain scope of changes
3. Add detailed commit messages explaining rationale
4. Consider scheduling discussion with reviewers if needed

### Emergency Fixes
For critical issues found in review:
1. Prioritize the fix over other feedback
2. Create focused commit addressing the critical issue
3. Push it to the PR branch immediately
4. Address remaining feedback in follow-up commits

## Troubleshooting

### PR Update Fails
1. **Check PR number**: Verify the PR and its head branch (`gh pr view <number> --json headRefName`)
2. **Check permissions**: Ensure you can push to the head branch
3. **Verify commits**: Confirm new commits exist locally and are ahead of the remote (`git status -sb`)
4. **Network issues**: Check the connection and sign-in with `gh auth status`

### Commit Strategy Confusion
1. **Ask user preference**: When uncertain, ask for guidance
2. **Document decision**: Explain reasoning in commit message
3. **Test approach**: Verify chosen strategy works as expected

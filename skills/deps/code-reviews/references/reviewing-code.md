# Reviewing Code Changes

## Overview
Comprehensive framework for providing code review feedback on both local changes and remote pull requests. This covers analyzing code modifications across six critical dimensions: correctness, performance, security, maintainability, architecture, and testing.

## Review Framework
You **MUST** analyze code across these six dimensions:

1. **Correctness** - Logic accuracy, edge cases, potential bugs
2. **Performance** - Algorithmic complexity, memory usage, scalability
3. **Security** - Vulnerabilities, input validation, security practices
4. **Maintainability** - Code clarity, documentation, sustainability
5. **Architecture** - Design patterns, separation of concerns, integration
6. **Testing** - Test coverage, quality, testability

## Review Process

### For Local Changes
1. **Change Analysis**
   - Identify modified files in the workspace
   - Understand the purpose and context of modifications
   - Check for related files that might need updates

### For Remote Pull Requests
1. **Access Review**
   - Use `gh pr view <number>` and `gh pr diff <number>` to read the PR (pass `--repo <owner>/<repo>` for another repository)
   - If the URL points at a specific commit (`.../pull/<number>/commits/<sha>`), review that commit
   - Extract code changes and context from the PR description, comments (`gh pr view <number> --comments`) and checks (`gh pr checks <number>`)

### Common Review Steps
2. **Executive Summary**
   - Brief description of what was changed and why
   - Overall quality assessment of the modifications
   - Key concerns or strengths in the changes

3. **Categorized Feedback**
   - Organize by the six dimensions above
   - Use severity indicators: Critical, Important, Minor
   - Provide specific file and line references

4. **Recommendations**
   - For local changes: improvements needed prior to opening a new PR or pushing a new revision
   - For remote reviews: Feedback for the author
   - Identify missing tests or documentation
   - Flag potential integration issues

5. **Assessment**
   - For local: Ready to commit, Needs fixes, Major rework needed
   - For remote: Approve, Request changes, or Needs discussion
   - Summary of must-fix vs nice-to-have items

## Quality Gates
You **MUST** flag these production-critical issues:

- Resource leaks (memory, connections, file handles)
- Race conditions in concurrent code
- Missing error handling or logging
- Input validation vulnerabilities
- Performance bottlenecks in critical paths
- Security vulnerabilities

## Review Categories

### Correctness
**Key Questions:**
- Does the code work as intended?
- Are edge cases handled properly?
- Are null checks in place?
- Are error conditions addressed?

**Common Issues:**
- Off-by-one errors in loops
- Null pointer exceptions
- Incorrect conditional logic
- Missing error handling

### Performance
**Key Questions:**
- What's the algorithmic complexity (O(n))?
- Are there unnecessary database queries?
- Is memory usage reasonable?
- Will this scale under load?

**Common Issues:**
- N+1 query problems
- Inefficient algorithms
- Memory leaks
- Blocking operations in critical paths

### Security
**Key Questions:**
- Is input properly validated?
- Are there SQL injection vulnerabilities?
- Is sensitive data properly handled?
- Are authentication/authorization checks in place?

**Common Issues:**
- SQL injection vulnerabilities
- XSS vulnerabilities
- Hardcoded secrets
- Missing input validation

### Maintainability
**Key Questions:**
- Is the code readable and well-documented?
- Are variable names descriptive?
- Is there code duplication?
- Can others easily understand and modify it?

**Common Issues:**
- Poor naming conventions
- Lack of comments
- Code duplication
- Overly complex functions

### Architecture
**Key Questions:**
- Does it follow SOLID principles?
- Are abstractions appropriate?
- Is separation of concerns maintained?
- Does it fit the existing system design?

**Common Issues:**
- Tight coupling
- Violation of single responsibility
- Inappropriate dependencies
- Breaking existing patterns

### Testing
**Key Questions:**
- Are unit tests included?
- Is test coverage adequate?
- Are edge cases tested?
- Are integration tests needed?

**Common Issues:**
- Missing unit tests
- Poor test coverage
- No edge case testing
- Brittle tests

## Severity Levels

### Critical
**Must fix before merging**
- Security vulnerabilities
- Correctness issues that cause failures
- Breaking changes without proper migration
- Resource leaks

### Important
**Should fix for maintainability and team standards**
- Performance issues
- Architecture violations
- Missing documentation
- Inadequate testing

### Minor
**Nice-to-have improvements for code quality**
- Style improvements
- Better variable names
- Code organization
- Additional comments

## Review Output Structure

### Standard Review Format
```markdown
## Change Analysis
Modified files: [list of files]
Purpose: [brief description of changes]
Review type: [Local changes | PR #123 at commit <sha>]

## Executive Summary
[Brief assessment of overall quality and readiness]

## Critical Issues
[Must-fix items that block merging]

## Important Issues
[Should-fix items for maintainability]

## Minor Improvements
[Nice-to-have suggestions]

## Positive Observations
[Good practices to reinforce]

## Assessment: [Ready to commit/Approved | Needs fixes | Major rework needed]
[Summary of next steps]
```

### Feedback Examples
```markdown
**Critical - Line 45**: SQL injection vulnerability
Current: `query = "SELECT * FROM users WHERE id = " + userId`
Fix: Use parameterized queries: `query = "SELECT * FROM users WHERE id = ?"`

**Important - Lines 23-35**: Consider extracting validation logic
The validation code is duplicated. Extract to a separate validator class.

**Minor - Line 12**: Variable naming
`d` is unclear. Consider `duration` or `delayInSeconds`
```

## Code Review Flow

```mermaid
flowchart TD
    Start[Review Request] --> Type{Review Type?}

    Type -->|Local Changes| Local[git diff/status]
    Type -->|PR Link| Remote[gh pr view / gh pr diff]

    Local --> Analyze[Analyze Changes]
    Remote --> Extract[Extract Code Changes]
    Extract --> Analyze

    Analyze --> Six{Six Dimensions}

    Six --> Correct[Correctness]
    Six --> Perf[Performance]
    Six --> Sec[Security]
    Six --> Maint[Maintainability]
    Six --> Arch[Architecture]
    Six --> Test[Testing]

    Correct --> Categorize[Categorize by Severity]
    Perf --> Categorize
    Sec --> Categorize
    Maint --> Categorize
    Arch --> Categorize
    Test --> Categorize

    Categorize --> Critical{Critical Issues?}
    Critical -->|Yes| Rework[Major Rework Needed]
    Critical -->|No| Important{Important Issues?}
    Important -->|Yes| Fix[Needs Fixes]
    Important -->|No| Ready[Ready/Approved]

    style Critical fill:#ff9999
    style Important fill:#ffcc99
    style Ready fill:#99ff99
```

## Engineering Standards

### Code Quality Principles
- SOLID principles adherence
- Proper error handling and logging
- Resource management best practices
- Security-first mindset
- Scalability considerations
- Clean code principles

### Review Checklist
- [ ] Code compiles and tests pass
- [ ] Logic is correct and handles edge cases
- [ ] Performance is acceptable for expected load
- [ ] Security vulnerabilities are addressed
- [ ] Code is readable and maintainable
- [ ] Architecture fits system design
- [ ] Tests provide adequate coverage

## Remote Review Access

### Pull Request URLs
For PR links, you **MUST** read the PR with `gh` (or a web reader tool when `gh` is unavailable):

**Supported URL formats:**
- Base PR: `https://github.com/<owner>/<repo>/pull/123`
- Specific commit: `https://github.com/<owner>/<repo>/pull/123/commits/<sha>`
- Diff view: `https://github.com/<owner>/<repo>/pull/123/files`

**Process:**
1. Read the PR with `gh pr view 123 --repo <owner>/<repo>` and `gh pr diff 123 --repo <owner>/<repo>`
2. Extract code changes and context
3. Apply the six-dimension review framework
4. Provide structured feedback with `gh pr review` or inline comments

## Quick Reference

| Focus Area | Key Questions |
|------------|---------------|
| Correctness | Edge cases handled? Null checks? Error conditions? |
| Performance | O(n) complexity? Memory usage? Database queries? |
| Security | Input validation? SQL injection? XSS prevention? |
| Maintainability | Clear naming? Documentation? Code duplication? |
| Architecture | SOLID principles? Proper abstractions? Dependencies? |
| Testing | Unit tests? Integration tests? Edge case coverage? |

## Common Patterns

### Local Change Review
```bash
# Check what files were modified
git status --porcelain

# Review the changes
git diff

# Provide structured feedback based on six dimensions
```

### Remote PR Review
```bash
# Read the PR, its diff and its checks
gh pr view 123 --comments
gh pr diff 123
gh pr checks 123

# Inline comments: write review.json with "event", "body" and "comments"
# (each comment has "path", "line" and "body"), then post it
gh api repos/{owner}/{repo}/pulls/123/reviews --input review.json

# Or leave one overall verdict
gh pr review 123 --comment --body "Summary of findings"
gh pr review 123 --request-changes --body "Must-fix items listed inline"
gh pr review 123 --approve --body "Looks good"
```

## Common Mistakes

### Focusing Only on Syntax
**Problem:** Only checking for syntax errors or style issues instead of deeper analysis
**Fix:** Address correctness, performance, and security concerns first. Use the six-dimension framework systematically.

### Missing Context
**Problem:** Reviewing code without understanding business requirements or system architecture
**Fix:** Ask for context about the feature, expected behavior, and how it fits into the larger system before reviewing.

### Overwhelming Feedback
**Problem:** Providing too many minor suggestions that obscure critical issues
**Fix:** Prioritize by severity (Critical > Important > Minor) and limit minor suggestions to the most impactful ones.

### Not Explaining Why
**Problem:** Suggesting changes without explaining the reasoning or benefits
**Fix:** Always explain the 'why' behind suggestions with concrete examples and reference standards or patterns.

### Inconsistent Severity Assessment
**Problem:** Marking style issues as critical or security issues as minor
**Fix:** Use consistent severity criteria: Critical = blocks production, Important = affects maintainability, Minor = nice-to-have improvements.

### Missing Positive Feedback
**Problem:** Only pointing out problems without acknowledging good practices
**Fix:** Include "Positive Observations" section to reinforce good patterns and boost developer confidence.

### Not Using gh for Remote Reviews
**Problem:** Reviewing a PR from a partial copy of the page instead of its full diff and comments
**Fix:** Always read remote PRs with `gh pr view` and `gh pr diff` (or a web reader tool when `gh` is unavailable).

## Advanced Review Techniques

### Architectural Review
- Evaluate design patterns used
- Check for proper separation of concerns
- Assess impact on existing system
- Consider future extensibility

### Performance Review
- Analyze algorithmic complexity
- Check for potential bottlenecks
- Evaluate resource usage
- Consider scalability implications

### Security Review
- Check for common vulnerabilities (OWASP Top 10)
- Validate input sanitization
- Review authentication/authorization
- Assess data handling practices

### Testing Review
- Evaluate test coverage and quality
- Check for edge case testing
- Assess test maintainability
- Verify integration test needs

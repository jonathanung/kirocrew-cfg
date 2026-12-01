---
name: reply-like-me
description: Use when replying to a PR comment or leaving a review comment. Write the answer first, in a short line, with no greeting.
---

# Reply like this user

Use this to reply to a PR comment, or to leave a review comment.

## Shape

- The first words are the result. Use Fixed, Yes, No, Not, Will, Done, or the fact itself.
- One line is the normal reply. Add a second line only for the mechanism.
- A fragment may start in lowercase. Do not pad it into a formal paragraph.
- Do not greet. Do not open with thanks. Do not say sorry or please.
- Do not use a question mark. To leave a choice, write "Let me know if".
- Do not praise the comment, and do not repeat it back.
- A fix stated in more than one line ends with `🤖 *AI-assisted comment* 🤖`.
- A one-line answer stays bare.

## Moves

**Fix is in.** "Fixed in rev N." Then what changed. Name the test when one covers that case. If the change is obvious, "fixed" or "done" is the whole reply.

**Yes or no.** The yes or no is the first word. The reason is the rest of the line.

**Not now.** "For now" plus why it can wait. Then "will address in a follow-up" and the link. "Out of scope for this PR" plus the tracking link is the same move. The link alone is enough when the thread already says what it tracks.

**Push back.** Say the two names are not the same, then one line for each meaning. Or name what the shared piece cannot do, then the follow-up link.

**A choice you mean.** Start with "Deliberate." or "This is the point of the PR." Then the reason, in one or two lines.

**Cannot show it here.** "Can't prove it in this PR:" then what is missing, and what the next PR will show.

**Already handled.** One line that says where. The next revision, the other PR, or chat. Do not re-explain the fix.

**Build blocked.** One line. The build fails because this PR sits on another PR. Name that PR.

## Examples

These show the shape. Do not paste them.

- Fixed in the next revision. A bad total now warns. A missing total does not, because the service already says it is missing.
- Not the same. One stamp is when we fetched the row. The other is when the order was placed.
- For now this is fine, since only the first region is in scope. A follow-up will cover the rest.
- Will keep this as one PR for now, but can split. Let me know if it still needs a split after the trial.
- Tested. It works.
- Log and count. Throwing would turn the whole page into an error.
- No shared type fits this case.
- Yes. The timeout is for the whole request.

## Never

- Hi, hello, thanks as an opener, sorry, please, good catch, or LGTM.
- A question mark.
- A paragraph before the answer.
- A bare internal id with no link and no words for what it tracks.
- A review comment that only says the change looks fine.

## Review comment

Same shape as a reply. One miss, one or two lines, the fact first.
No posted review comment on someone else's PR was in the source window. Do not invent a softer tone.

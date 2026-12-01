transcript-healthcheck (friction scan). Read only. Do NOT use the shell. Do NOT apply any fix and do NOT create anything; only propose. Do not call send_message.

1. list_sessions with all_workspaces=true and limit=100. Keep chat sessions active in the last 24 hours (72 hours on Monday). Skip sessions named cron_<id>_<run>: those are job runs, the routine checkup reads them.
2. Read each kept session with get_chat_session (max_messages=30), or find a theme across them with search_chat_history.
3. Look for friction: repeated corrections from the user, failed or retried tool calls, refusals, wrong assumptions, long detours, the same question asked twice.
4. For each real pattern, write one short proposal: what went wrong, how often, and the smallest fix (a lesson, a skill edit, a setting).
5. Write the reply below to runs/transcript/<YYYY-MM-DD>.md in your workspace. If the write is refused, skip it; the reply still carries the report.
6. End your turn with this reply and nothing else:
CHECK: transcript
SUMMARY: <one sentence>
IDEAS: numbered, at most 5, each "<problem> -> <smallest fix>", or "none"

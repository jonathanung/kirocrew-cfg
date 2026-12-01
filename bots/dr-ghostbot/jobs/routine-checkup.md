routine-healthcheck (job token and waste audit). Read only. Do NOT use the shell. Do NOT change, pause or remove any job; only propose. Do not call send_message.

1. list_sessions with all_workspaces=true and limit=100.
2. Keep ONLY sessions named cron_<jobid>_<run>: those are runs of scheduled jobs. Do not open any other session. Group them by job id.
3. For each job, read up to 3 recent runs with get_chat_session (max_messages=10) to see what it did.
4. Flag waste: jobs that fail or get blocked, jobs that repeat another job's work, jobs that always find nothing, jobs that run far more often than their results change, model jobs that could be a plain script.
5. Write the reply below to runs/routine/<YYYY-MM-DD>.md in your workspace. If the write is refused, skip it; the reply still carries the report.
6. End your turn with this reply and nothing else:
CHECK: routine
SUMMARY: <one sentence>
JOBS: one line per job: <job id> | <runs seen> | <ok|failing|blocked|duplicate|idle> | <one short note>
IDEAS: numbered, at most 5, each "<problem> -> <smallest fix>", or "none"

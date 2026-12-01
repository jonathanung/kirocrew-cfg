mate-healthcheck (are bots bringing value with little friction and waste?). Read only. Do NOT use the shell. Do NOT change, pause, delete or message any bot; only report and propose. Do not call send_message.

1. Call select_crew first. Its roster is the list of CURRENT bots. Check only these; ignore threads of bots that are gone.
2. list_sessions with all_workspaces=true and limit=100. Each bot has a thread named after it (agent=<bot key>) and worker sessions it created (agent=kirocrew-mate-worker). Keep only sessions of bots on the roster.
3. For each roster bot, read its thread's last 20 messages with get_chat_session. A bot with no thread in the list is "idle", never "skipped".
4. Judge each: VALUE (real work it finished in the last 7 days), FRICTION (corrections, blocks, repeated questions, approvals waiting), WASTE (unused for 3+ days, duplicate of another bot, many messages for little result).
5. Write the reply below to runs/mates/<YYYY-MM-DD>.md in your workspace. If the write is refused, skip it; the reply still carries the report.
6. End your turn with this reply and nothing else:
CHECK: mates
SUMMARY: <one sentence>
MATES: one line per roster bot: <display name> | <active|idle|stuck> | <last active ISO time> | value: <short> | friction: <short or none>
IDEAS: numbered, at most 5, each "<problem> -> <smallest fix>", or "none"

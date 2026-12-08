## Xingchi API (gpt-6.1-sol): long tasks go through `relay`

Xingchi cuts every session off at about 100 requests (each tool call is one).
Near the cap it gives no error: it just stops returning tool calls, so the
agent seems to "lose its tools". Do not babysit sessions or ask the user to
explain this again. For any job that may need more than ~80 tool calls, from
the project folder, in PowerShell:

    relay "<complete, self-contained task: goal, constraints, how to verify>" -Window

`relay` runs fresh `codex exec` sessions on Xingchi back to back, in its own
window. Each leg reads and updates `.relay/HANDOFF.md` and commits
checkpoints; the loop stops when the first line becomes `STATUS: DONE` or
`STATUS: BLOCKED: <question>`.

- `-Window` returns within seconds, and only after the new window really entered its loop: it prints `relay: RUNNING ... (pid N)`. Anything else means it is NOT running; tell the user so.
- Always use `-Window`. Do not start relay as a background command in your own terminal: your app kills it when the command, terminal or chat ends.
- Never tell the user a relay is working, or how far it got, without checking first: run `relay -Status` in the relay's folder (one call; prints RUNNING or NOT running plus the top of HANDOFF.md). Do not poll in a loop, every check is one of your own requests: check when the user asks, or at most every 10 minutes.
- One writer per folder. If you or another agent will keep editing this folder, or another relay runs here, add `-Worktree`: relay works in a new git worktree and branch next to the repo; merge the branch when it is done.
- If your prompt says you are a relay leg, never start relay.
- Continue a stopped run: `relay -Window` (no task), in the folder that holds `.relay/`.
- Options: `-Effort medium|high|xhigh|max` (default high), `-MaxLegs N` (default 30).
- gh and git work directly inside relay legs.

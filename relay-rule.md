## Xingchi workers through `relay`: only when the user asks

Do the user's work yourself, however big it is. Never hand it to `relay` on
your own initiative.

If you run on Xingchi (gpt-6.1-sol) yourself: it cuts a session off at about
100 requests, and near the cap your tool calls just stop, with no error. That
is the session cap, not lost permissions. Commit as you go, so a new session
can pick up from git.

Use `relay` only when the user explicitly asks to delegate to Xingchi or a
smaller model ("giao cho xingchi", "dùng relay", "để model nhỏ làm"...). Then
you are the supervisor and you answer for the result:

1. Split the job into sub-tasks of about 50 tool calls each. Write each one
   self-contained: goal, files, constraints, and a "Done when" list of
   measurable criteria.
2. Start one with a check that measures the output itself (the data, the
   rendered result, the numbers), not only that existing tests still pass.
   Workers pass checks to the letter (one hid a button so a row fit), so word
   them so that gaming them fails:

       relay "<sub-task>" -Check "<PowerShell command>" -Window

   It must print `relay: RUNNING ... (pid N)`; anything else means it is NOT
   running. `REFUSED: ...` (from `relay -Wait`, usually within a minute) carries Xingchi's
   own reason, usually a dead key or a client it does not accept: tell the user,
   do not retry, never disguise the client. A check that needs quotes goes in a script file. Add
   `-Worktree` if you or anyone else will edit this folder meanwhile: one
   writer per folder.
3. Wait, in the relay's folder: `relay -Wait -Minutes 9`, with a command
   timeout above 9 minutes (Claude Code: run it in the background and you are
   told when it ends). Exit 3 = still running: run it again. 0 = done and the
   check passed, 2 = blocked (the worker's question is in the report),
   1 = check failed, stalled or out of legs. Do not poll more often.
4. Review before you accept. The report gives the result, the check output
   (relay ran it itself), the commits and diffstat since the sub-task began,
   and the worker's "Done when" evidence. DONE + check PASSED proves only the
   check. Yourself: read the diff (`git diff <base>`) against every Done-when
   item and look for gaming (hidden, skipped, special-cased, weakened tests);
   open any screenshots; run the full suite, dependents included; check any
   failure the worker calls "unrelated" against the base commit; make sure
   Vietnamese text in files is not "?". Expect about half to need a second round.
5. Not right: send it back, same folder, with specific feedback:
   `relay "Fix: <what is wrong, where, what done looks like>" -Check "<cmd>" -Window`.
   Blocked: answer it yourself if you can, else ask the user.
6. Tell the user what was done and how you verified it. Never report progress
   you did not check (`relay -Status` reports without waiting).

- If your prompt says you are a relay worker leg, never run `relay`.
- Options: `-Effort medium|high|xhigh|max` (default high), `-MaxLegs N` (default 30),
  `-QuietMinutes N` (default 20: a session silent that long is closed and replaced).
- Workers are real, visible Codex sessions with a program, login and history of their
  own in `~/.relay`; the user's own Codex keeps its login, settings and history. Xingchi refuses
  `codex exec` and OpenCode.
- Xingchi bans keys for test questions, IQ tests, gateways and shared or rotated
  accounts: give workers real jobs only, and never call Xingchi yourself.
- relay picks a model Xingchi serves (Sol, else Astra, else what it lists), also midway;
  the report's `model:` line names it. If it changed, review that part more closely.
- gh and git work directly inside the worker.

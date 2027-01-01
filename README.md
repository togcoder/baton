<p align="center">
  <img src="docs/images/hero.png" alt="Baton. Long agent jobs, passed from one session to the next: session 1 reaches the request limit and writes HANDOFF.md, session 2 reads it and carries on, then your check has to pass." width="100%">
</p>

[![test](https://github.com/togcoder/baton/actions/workflows/ci.yml/badge.svg)](https://github.com/togcoder/baton/actions/workflows/ci.yml)

**English** | [Tiếng Việt](README.vi.md)

Some model providers cut a coding agent off after about 100 requests. There is no error: the agent simply stops being able to use its tools, halfway through your job.

Baton turns that limit into a relay race. One command, `relay`, starts a worker session, has it write down its progress, and opens a fresh session when the old one runs out. The new session reads the notes and the git history, then carries on. When the worker says it is done, Baton runs **your** check before anyone believes it.

```powershell
relay "Fix every failing test in this repo and commit." -Check "npm test" -Window
relay -Wait
```

## A real run

A job of 130 separate steps, deliberately longer than one session allows, run on 30 December 2026:

- the first session stopped after 94 turns;
- the next one took over 4 seconds later;
- all 130 steps were correct, with none skipped or repeated, in about 15 minutes.

## Why not just a loop?

- **The worker does not grade itself.** Baton runs the check in its own process and reports the result, the output, the commits and the size of the diff since the job began.
- **Work survives.** Each step is committed and the state lives in `HANDOFF.md`, so a crash or a reboot costs you one session at most.
- **It knows when to stop.** Two sessions in a row without progress end the run. A real question ends it too, with `BLOCKED` and the question.
- **It says why it cannot start.** A dead key or a refused client is reported as `REFUSED`, usually within a minute, with the provider's own words.
- **It copes with a model change.** If the model disappears midway, the next session picks another one the provider offers, and the report names it.
- **Parallel work stays apart.** With `-Worktree`, a job runs in its own copy of the repository, on its own branch.

## Let a stronger model supervise

Baton works best with two roles. A capable agent, such as Claude Code or Codex, splits the job and reviews the results. A cheaper worker does the long middle part.

```mermaid
flowchart TD
  A[You ask for a job] --> B[Supervisor agent]
  B -->|sub-task and check| C[Worker, session 1]
  C -->|HANDOFF.md| D[Worker, session 2]
  D --> E{Your check}
  E -->|report| F[Supervisor reads the diff]
  F -->|not right: notes| B
  F -->|right| G[Accepted]
```

The installer adds a short [rule](relay-rule.md) to the agents on your machine: Codex, Claude Code, OpenCode, Antigravity and DeepSeek Harness. They delegate only when you ask them to. Otherwise they do the work themselves.

## Install

You need Windows, git, [Node.js](https://nodejs.org) and a key for the provider. Baton is currently set up for Xingchi, the provider it was built around.

```powershell
gh repo clone togcoder/baton
cd baton
powershell -ExecutionPolicy Bypass -File install.ps1
```

The installer puts a [Codex](https://github.com/openai/codex) for the workers in `~/.relay`, with settings, login and history of its own. The Codex you use yourself keeps its login, settings and history; it only gets the rule above in its `AGENTS.md`. The key goes into an environment variable, never into a file in the repository. Everything baton keeps is in that one folder, so to keep it on another drive, move it there and leave a link (`mklink /J`) in its place. You can run the installer again at any time to update.

## Commands

| Command | What it does |
| :--- | :--- |
| `relay "task"` | Runs the job in this window |
| `relay .\task.md` | Reads the job from a file |
| `-Check "command"` | The command that has to pass before the job counts as done |
| `-Window` | Runs in its own minimised window, which closes when the job ends |
| `-Worktree` | Works in a separate copy on a new branch, in `~/.relay/worktrees` |
| `-Effort medium\|high\|xhigh\|max` | How hard the worker thinks |
| `relay -Wait -Minutes 30` | Waits, then prints the report |
| `relay -Status` | Prints the report now |
| `relay` | Continues an unfinished job in this folder |

## Before you use it

- **Workers act without asking.** Codex runs with approvals and its sandbox turned off, so a worker can do nearly anything you can do on that machine. `-Worktree` protects your files from mix-ups. It is not a sandbox.
- **A passing check proves only what it checks.** In real use, about half of the jobs came back clean the first time. The common failure was meeting the letter of the check and missing its point. Read the diff.
- **Providers change their rules.** Baton opens the real, unmodified Codex in a window and never poses as another client. If your provider does not allow automated use, do not use it there.

The [Vietnamese README](README.vi.md) goes further into how it works. The tests use a stand-in for Codex, so they cost no requests: `powershell -ExecutionPolicy Bypass -File test.ps1`.

## License

[Apache 2.0](LICENSE).

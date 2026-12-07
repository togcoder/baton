<#
relay - run one long task on Xingchi (gpt-6.1-sol) through `codex exec`,
one fresh Codex session per "leg".

Xingchi cuts every session off at about 100 requests (near the cap it stops
returning tool calls, with no error). Each leg is a new session, so it gets a
new budget; the agent keeps .relay/HANDOFF.md current, and the next leg starts
from it. No supervisor needed.

  relay "task text"                 # run in the project folder
  relay .\task.md -Effort xhigh     # task from a file
  relay                             # continue the task already in .relay/
  relay "task text" -Window         # run in its own window, return at once
                                    # (for agents: waiting/polling costs requests)
  relay "task text" -Worktree       # work in a new git worktree + branch, so
                                    # other agents can keep using this folder

Ends when HANDOFF.md starts with "STATUS: DONE" (exit 0), with
"STATUS: BLOCKED: <question>" (exit 2: replace that line with your answer,
run `relay` again), or after 2 legs that change nothing (exit 1).
Needs the XINGCHI_API_KEY environment variable (install.ps1 sets it).
#>
param(
    [Parameter(Position = 0)] [string]$Task,
    [ValidateSet('medium', 'high', 'xhigh', 'max')] [string]$Effort = 'high',
    [int]$MaxLegs = 30,
    [switch]$Window,
    [switch]$Worktree
)

# Apps started before the key was saved don't have it in their environment yet.
if (-not $env:XINGCHI_API_KEY) { $env:XINGCHI_API_KEY = [Environment]::GetEnvironmentVariable('XINGCHI_API_KEY', 'User') }
if (-not $env:XINGCHI_API_KEY) { Write-Error 'XINGCHI_API_KEY is not set. Run install.ps1.'; exit 1 }

try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch {}  # show Vietnamese output

if ($Task -and (Test-Path -LiteralPath $Task -PathType Leaf)) { $Task = Get-Content -LiteralPath $Task -Raw -Encoding UTF8 }

$work = (Get-Location).Path
if ($Worktree) {
    if (-not $Task) { Write-Error '-Worktree needs a task.'; exit 1 }
    $root = git rev-parse --show-toplevel 2>$null
    if ($LASTEXITCODE -ne 0) { Write-Error '-Worktree needs a git repo with at least one commit.'; exit 1 }
    $branch = 'relay-' + (Get-Date -Format 'MMdd-HHmmss')
    $work = Join-Path (Split-Path $root) ((Split-Path $root -Leaf) + '-' + $branch)
    git worktree add -q $work -b $branch
    if ($LASTEXITCODE -ne 0) { exit 1 }
    Write-Host "relay: working in $work on branch $branch. Merge that branch when done."
}

$dir = Join-Path $work '.relay'
$taskFile = Join-Path $dir 'TASK.md'
$handoff = Join-Path $dir 'HANDOFF.md'
New-Item -ItemType Directory -Force $dir | Out-Null

# Keep .relay/ out of git without touching the repo's .gitignore.
$exclude = git -C $work rev-parse --path-format=absolute --git-path info/exclude 2>$null
if ($LASTEXITCODE -eq 0 -and $exclude -and -not (Select-String -Quiet -SimpleMatch '.relay/' $exclude -ErrorAction SilentlyContinue)) {
    New-Item -ItemType Directory -Force (Split-Path $exclude) | Out-Null
    Add-Content $exclude '.relay/'
}

if ($Task) {
    [IO.File]::WriteAllText($taskFile, $Task, (New-Object System.Text.UTF8Encoding $false))
    Remove-Item $handoff -ErrorAction SilentlyContinue      # new task, fresh handoff
} elseif (-not (Test-Path $taskFile)) {
    Write-Error 'No task. Usage: relay "what to do"   (or a .md file path)'; exit 1
}

if ($Window) {
    # Task is already in .relay/TASK.md, so the new window just continues it.
    Start-Process powershell -WorkingDirectory $work -ArgumentList @(
        '-NoExit', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"", '-Effort', $Effort, '-MaxLegs', $MaxLegs)
    Write-Host "relay: started in a new window. Progress: $handoff"
    exit 0
}

# Prompt stays ASCII: PowerShell 5.1 pipes mangle Vietnamese, so the task travels as a file.
$protocol = @'
You are one leg of a relay working on one TASK. Rules:
- This session is cut off after about 100 model requests (every tool call is one), possibly mid-step, with no warning. The next leg sees only the files and .relay/HANDOFF.md.
- Start by reading .relay/HANDOFF.md if it exists, plus `git status` and `git log --oneline -5` in a git repo. Never redo finished work.
- After every meaningful step (files changed, test run, commit, decision), rewrite .relay/HANDOFF.md: done, next (concrete), gotchas. At most 40 lines.
- In a git repo, commit each working checkpoint.
- gh and git work directly in this shell; no proxy tricks needed.
- You are already inside relay: never run `relay` yourself.
- When the whole TASK is done and verified, make the first line of .relay/HANDOFF.md exactly: STATUS: DONE
- If only the user can decide something, make the first line: STATUS: BLOCKED: <question>   and stop.

The TASK is the file .relay/TASK.md (UTF-8). Read it first.
'@

function Read-Handoff { if (Test-Path $handoff) { Get-Content $handoff -Raw -Encoding UTF8 } else { '' } }

$stall = 0
for ($leg = 1; $leg -le $MaxLegs; $leg++) {
    $before = Read-Handoff
    $first = ($before -split "`r?`n")[0].TrimStart([char]0xFEFF)
    if ($first -match '^STATUS:\s*DONE') { Write-Host 'relay: DONE. See .relay/HANDOFF.md'; exit 0 }
    if ($first -match '^STATUS:\s*BLOCKED') {
        Write-Host "relay: $first"
        Write-Host 'Replace that line in .relay/HANDOFF.md with your answer, then run: relay'
        exit 2
    }

    Write-Host "`n===== relay leg $leg / $MaxLegs =====" -ForegroundColor Cyan
    $protocol | codex exec --skip-git-repo-check -C $work `
        -c model_provider=xingchi `
        -c model_providers.xingchi.name=Xingchi `
        -c model_providers.xingchi.base_url=https://api.xingchiapi.com/v1 `
        -c model_providers.xingchi.env_key=XINGCHI_API_KEY `
        -c model_providers.xingchi.wire_api=responses `
        -c model_reasoning_effort=$Effort `
        -m gpt-6.1-sol -

    if ((Read-Handoff) -eq $before) {
        $stall++
        if ($stall -ge 2) { Write-Host 'relay: 2 legs changed nothing, stopping. Read the output above.'; exit 1 }
        Start-Sleep 15      # likely a network/gateway hiccup; give it a moment
    } else { $stall = 0 }
}
Write-Host "relay: reached MaxLegs=$MaxLegs without STATUS: DONE"; exit 1

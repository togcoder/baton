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
  relay -Status                     # is a relay really running here? + HANDOFF head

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
    [switch]$Worktree,
    [switch]$Status
)

# Report errors and exit with a code; don't let a caller's 'Stop' turn them into exceptions.
$ErrorActionPreference = 'Continue'

# .relay/RUNNING holds "<pid>|leg N/M|<time>" of the relay loop working in a folder.
function Get-RelayPid($relayDir) {
    $file = Join-Path $relayDir 'RUNNING'
    if (-not (Test-Path $file)) { return $null }
    $id = 0
    if (-not [int]::TryParse(((Get-Content $file -Raw) -split '\|')[0], [ref]$id)) { return $null }
    # ponytail: a recycled pid that is another powershell reads as running; check the command line if that ever bites.
    $p = Get-Process -Id $id -ErrorAction SilentlyContinue
    if ($p -and $p.ProcessName -eq 'powershell') { $id } else { $null }
}

if ($Status) {
    $here = Join-Path (Get-Location).Path '.relay'
    $id = Get-RelayPid $here
    if ($id) { Write-Host "relay: RUNNING (pid $id, $(((Get-Content (Join-Path $here 'RUNNING') -Raw).Trim() -split '\|')[1..2] -join ', '))" }
    else { Write-Host 'relay: NOT running in this folder' }
    $h = Join-Path $here 'HANDOFF.md'
    if (Test-Path $h) { Get-Content $h -TotalCount 10 -Encoding UTF8 } else { Write-Host '(no .relay/HANDOFF.md yet)' }
    exit 0
}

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
$running = Join-Path $dir 'RUNNING'

# One writer per folder: a second relay here would overwrite TASK.md / HANDOFF.md.
$other = Get-RelayPid $dir
if ($other -and $other -ne $PID) {
    Write-Error "A relay is already running in $work (pid $other). Use -Worktree for a parallel task, or relay -Status."
    exit 1
}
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
    # Launch through WMI, not as a child of this shell: agent apps (Antigravity,
    # Codex) run each command in a job object and kill its whole process tree
    # when the command ends, which used to take the relay window with it.
    $cmd = "powershell -NoExit -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Effort $Effort -MaxLegs $MaxLegs"
    $r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -ErrorAction SilentlyContinue `
        -Arguments @{ CommandLine = $cmd; CurrentDirectory = $work }
    if ($r -and $r.ReturnValue -eq 0) { $id = $r.ProcessId } else {
        Write-Warning 'WMI launch failed; using Start-Process, so the window may close when this shell does.'
        $id = (Start-Process powershell -WorkingDirectory $work -PassThru -ArgumentList @(
            '-NoExit', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"", '-Effort', $Effort, '-MaxLegs', $MaxLegs)).Id
    }
    # Say "running" only once the new window has really entered its loop.
    for ($i = 0; $i -lt 30 -and (Get-RelayPid $dir) -ne $id; $i++) { Start-Sleep 1 }
    if ((Get-RelayPid $dir) -ne $id) { Write-Error "The relay window (pid $id) did not start. Run relay without -Window to see why."; exit 1 }
    Write-Host "relay: RUNNING in its own window (pid $id), folder $work"
    Write-Host 'Check it later with: relay -Status   (run in that folder)'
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
"$PID|starting|$(Get-Date -Format s)" | Set-Content $running
try {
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
    "$PID|leg $leg/$MaxLegs|since $(Get-Date -Format s)" | Set-Content $running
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
} finally { Remove-Item $running -ErrorAction SilentlyContinue }   # also runs on exit

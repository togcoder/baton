<#
relay - hand one bounded sub-task to a Xingchi worker (a real Codex session) and report back to the supervising agent.

Xingchi cuts every session off at about 100 requests (near the cap it stops
returning tool calls, with no error). relay chains fresh sessions ("legs"):
each leg keeps .relay/HANDOFF.md current and the next one continues from it.
When the worker ends, relay runs the -Check command itself and leaves a
report, so the supervisor judges real output, not the worker's own claim.

Model: gpt-6.1-sol, or whichever model Xingchi serves instead, from the list that
Codex itself keeps. relay never sends Xingchi a test question: it bans keys for
that. If the model is withdrawn, the next leg continues on the one now served.
A leg that records nothing for -QuietMinutes is closed and the next one continues.

Workers run in their own Codex (~/.relay/cli) with their own home (~/.relay/codex),
so the Codex you use yourself keeps its login, settings and history untouched.

  relay "sub-task" -Check "python -m pytest -q" -Window   # start a worker, return at once
  relay -Wait -Minutes 30           # block until the worker ends (or time is up), then report
  relay -Status                     # report now, without waiting
  relay "Fix: ..." -Check "..." -Window    # send it back with feedback (new sub-task, same folder)
  relay "sub-task" -Worktree -Window       # work in a new git worktree + branch, in ~/.relay/worktrees
  relay                             # continue the sub-task already in .relay/ (this window)

Report: RUNNING / FINISHED: DONE|BLOCKED|STALLED|MAXLEGS|REFUSED, check PASSED/FAILED
with its output, commits and diffstat since the sub-task began, top of HANDOFF.
Exit codes of a run and of -Wait: 0 done and check passed, 2 blocked,
3 still running (-Wait timed out), 1 anything else.
Needs the XINGCHI_API_KEY environment variable (install.ps1 sets it).
#>
param(
    [Parameter(Position = 0)] [string]$Task,
    [string]$Check,
    [ValidateSet('medium', 'high', 'xhigh', 'max')] [string]$Effort = 'high',
    [int]$MaxLegs = 30,
    [string]$Model,         # try this model first
    [double]$QuietMinutes = 20,
    [switch]$Window,
    [switch]$Worktree,
    [switch]$Status,
    [switch]$Wait,
    [double]$Minutes = 30,
    [switch]$InWindow,      # internal: this is the relay's own window, show Codex in it
    [switch]$NoPause        # internal: test.ps1
)

# Report errors and exit with a code; don't let a caller's 'Stop' turn them into exceptions.
$ErrorActionPreference = 'Continue'
$utf8 = New-Object System.Text.UTF8Encoding $false
try { [Console]::OutputEncoding = $utf8 } catch {}  # show Vietnamese output

# Files in .relay/: TASK.md, HANDOFF.md, RUNNING ("<pid>|leg N/M|<time>" while a
# loop runs), RESULT (how the last run ended), BASE (commit the sub-task started
# from), CHECK_CMD (the -Check command), CHECK.txt (its exit code and output),
# MODELS (the models that worked on this sub-task, in order), PROTOCOL.md (the worker's rules).
function Get-RelayPid($d) {
    $file = Join-Path $d 'RUNNING'
    if (-not (Test-Path $file)) { return $null }
    $id = 0
    if (-not [int]::TryParse(((Get-Content $file -Raw) -split '\|')[0], [ref]$id)) { return $null }
    # ponytail: a recycled pid that is another powershell reads as running; check the command line if that ever bites.
    $p = Get-Process -Id $id -ErrorAction SilentlyContinue
    if ($p -and $p.ProcessName -eq 'powershell') { $id } else { $null }
}
function Read-Text($path) { if (Test-Path $path) { [IO.File]::ReadAllText($path, $utf8).Trim() } else { '' } }

function Get-ExitCode($d) {
    if (Get-RelayPid $d) { return 3 }
    $result = Read-Text (Join-Path $d 'RESULT')
    $check = Read-Text (Join-Path $d 'CHECK.txt')
    if ($result -like 'DONE*' -and (-not $check -or $check -like 'exit=0*')) { return 0 }
    if ($result -like 'BLOCKED*') { return 2 }
    1
}

function Show-Report($d) {
    $w = Split-Path $d
    $id = Get-RelayPid $d
    $result = Read-Text (Join-Path $d 'RESULT')
    if ($id) { Write-Host "relay: RUNNING (pid $id, $(((Read-Text (Join-Path $d 'RUNNING')) -split '\|')[1..2] -join ', '))" }
    elseif ($result -eq 'DONE') { Write-Host 'relay: FINISHED: worker says DONE. That proves only the check below; review the diff against TASK.md.' }
    elseif ($result) {
        Write-Host "relay: FINISHED: $result"
        if ($result -like 'REFUSED*') { Write-Host 'Tell the user what Xingchi said. Do not retry, and do not disguise the client. If it asks for a newer Codex, install.ps1 brings the workers one.' }
    }
    else { Write-Host 'relay: NOT running, and no result (never started, or killed)' }

    $used = Read-Text (Join-Path $d 'MODELS')
    if ($used) { Write-Host "model: $($used -split "`r?`n" -join ', then ')" }
    $cmd = Read-Text (Join-Path $d 'CHECK_CMD')
    $check = Read-Text (Join-Path $d 'CHECK.txt')
    if ($check) {
        $lines = $check -split "`r?`n"
        if ($lines[0] -eq 'exit=0') { Write-Host "check: PASSED   $cmd" }
        else {
            Write-Host "check: FAILED ($($lines[0]))   $cmd"
            $lines | Select-Object -Skip 1 | Select-Object -Last 25
        }
    } elseif ($cmd) { Write-Host "check: not run yet   $cmd" }
    else { Write-Host 'check: none given' }

    $base = Read-Text (Join-Path $d 'BASE')
    if ($base) {
        Write-Host "commits since $($base.Substring(0, 7)):"
        git -C $w log --oneline "$base..HEAD"
        Write-Host 'changed since then (committed + uncommitted):'
        git -C $w diff --stat $base 2>$null | Select-Object -Last 20   # 2>$null: CRLF warnings
        git -C $w status --short | Where-Object { $_ -like '[?][?]*' } | Select-Object -First 20   # new files git diff leaves out
    }
    Write-Host '--- .relay/HANDOFF.md ---'
    $h = Join-Path $d 'HANDOFF.md'
    if (Test-Path $h) { Get-Content $h -TotalCount 45 -Encoding UTF8 } else { Write-Host '(none yet)' }   # whole handoff, "Done when" included
}

if ($Status -or $Wait) {
    $here = Join-Path (Get-Location).Path '.relay'
    if ($Wait) {
        $deadline = (Get-Date).AddMinutes($Minutes)
        while ((Get-RelayPid $here) -and (Get-Date) -lt $deadline) { Start-Sleep 5 }
    }
    Show-Report $here
    if ($Wait) { exit (Get-ExitCode $here) } else { exit 0 }
}

# Apps started before the key was saved don't have it in their environment yet.
if (-not $env:XINGCHI_API_KEY) { $env:XINGCHI_API_KEY = [Environment]::GetEnvironmentVariable('XINGCHI_API_KEY', 'User') }
if (-not $env:XINGCHI_API_KEY) { Write-Error 'XINGCHI_API_KEY is not set. Run install.ps1.'; exit 1 }

if ($Task -and (Test-Path -LiteralPath $Task -PathType Leaf)) { $Task = Get-Content -LiteralPath $Task -Raw -Encoding UTF8 }

$relayHome = if ($env:RELAY_HOME) { $env:RELAY_HOME } else { "$HOME\.relay" }   # test.ps1 sets RELAY_HOME
$work = (Get-Location).Path
if ($Worktree) {
    if (-not $Task) { Write-Error '-Worktree needs a task.'; exit 1 }
    $root = git rev-parse --show-toplevel 2>$null
    if ($LASTEXITCODE -ne 0) { Write-Error '-Worktree needs a git repo with at least one commit.'; exit 1 }
    $branch = 'relay-' + (Get-Date -Format 'MMdd-HHmmss-fff')
    $work = "$relayHome\worktrees\" + (Split-Path $root -Leaf) + '-' + $branch      # everything relay keeps is in one folder, which can be a link to another drive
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
    # New sub-task: fresh handoff, base commit for the report, its own check.
    [IO.File]::WriteAllText($taskFile, $Task, $utf8)
    Remove-Item (Join-Path $dir 'HANDOFF.md'), (Join-Path $dir 'BASE'), (Join-Path $dir 'CHECK_CMD'), (Join-Path $dir 'MODELS') -ErrorAction SilentlyContinue
    $head = git -C $work rev-parse HEAD 2>$null
    if ($LASTEXITCODE -eq 0) { [IO.File]::WriteAllText((Join-Path $dir 'BASE'), $head, $utf8) }
    if ($Check) { [IO.File]::WriteAllText((Join-Path $dir 'CHECK_CMD'), $Check, $utf8) }
} elseif (-not (Test-Path $taskFile)) {
    Write-Error 'No task. Usage: relay "what to do"   (or a .md file path)'; exit 1
}
Remove-Item (Join-Path $dir 'RESULT'), (Join-Path $dir 'CHECK.txt') -ErrorAction SilentlyContinue

# The worker is the real Codex, unmodified, in a console window you can watch and type in:
# Xingchi accepts only that client (`codex exec` and OpenCode get 403, December 2026).
# Its program, settings, login and history live in ~/.relay, apart from the user's own ~/.codex.
$codex = "$relayHome\cli\node_modules\.bin\codex.cmd"
if (-not (Test-Path $codex)) { Write-Error "No Codex for the workers in $relayHome\cli. Run install.ps1."; exit 1 }
$codexHome = "$relayHome\codex"
New-Item -ItemType Directory -Force $codexHome | Out-Null
$config = "$codexHome\config.toml"
if (-not (Test-Path $config)) {
    [IO.File]::WriteAllText($config, @'
# Written by relay for its workers. Your own Codex (~/.codex) is separate.
model_provider = "xingchi"
check_for_update_on_startup = false

[model_providers.xingchi]
name = "Xingchi"
base_url = "https://api.xingchiapi.com/v1"
env_key = "XINGCHI_API_KEY"
wire_api = "responses"
'@, $utf8)
}
# Codex asks once per repository whether to trust it, and would wait for that answer forever.
$common = git -C $work rev-parse --path-format=absolute --git-common-dir 2>$null
foreach ($root in @($work, $(if ($common) { Split-Path $common })) | Where-Object { $_ }) {
    $entry = '[projects."' + $root.Replace('/', '\').ToLower().Replace('\', '\\') + '"]'
    if (-not (Read-Text $config).Contains($entry)) { [IO.File]::AppendAllText($config, "`n`n$entry`ntrust_level = `"trusted`"`n", $utf8) }
}

# Run one session and wait for its turn to end. Codex's window stays open after
# that, so read the session file it keeps, then close the window with everything
# the worker started in it. Sets $failed (why Codex gave up, if it did) and $hung.
function Invoke-Worker($prompt, $level = $Effort) {
    $script:failed = ''; $script:hung = $false
    $mark = 'relay-' + [guid]::NewGuid().ToString('N').Substring(0, 12)    # finds this session's file among parallel ones
    $show = if ($InWindow) { @{ NoNewWindow = $true } } else { @{ WindowStyle = 'Minimized' } }   # a relay window shows Codex in itself
    $began = $last = Get-Date
    # Agent apps give their commands TERM=dumb, and Codex then stops to ask "Continue anyway?";
    # its window is a real console, so drop that. Put both back: this may be the user's own shell.
    $mine = $env:CODEX_HOME, $env:TERM
    $env:CODEX_HOME = $codexHome; $env:TERM = $null
    try {
        $p = Start-Process $codex -WorkingDirectory $work -PassThru @show -ArgumentList '--dangerously-bypass-approvals-and-sandbox',
            '-m', $Model, '-c', "model_reasoning_effort=$level", "`"$prompt ($mark)`""
    } finally { $env:CODEX_HOME, $env:TERM = $mine }
    $file = $end = $null; $seen = ''
    try {
        while (-not $end) {
            Start-Sleep 1
            $exited = $p.HasExited                # before the last look at the file
            if (-not $file) {
                $file = Get-ChildItem "$codexHome\sessions" -Recurse -Filter *.jsonl -ErrorAction SilentlyContinue |
                    Where-Object { $_.CreationTime -ge $began.AddMinutes(-1) -and (Select-String -Quiet -SimpleMatch $mark -LiteralPath $_.FullName) } |
                    Select-Object -First 1 -ExpandProperty FullName
                if (-not $file -and ((Get-Date) - $began).TotalSeconds -gt 90) { $script:failed = 'Codex opened but began no session in 90 seconds; it may be asking something in its window'; return }
            }
            if ($file) {
                $tail = @(Get-Content -LiteralPath $file -Tail 5 -Encoding UTF8)
                if ("$tail" -ne $seen) { $seen = "$tail"; $last = Get-Date }
                $end = try {
                    $tail | Where-Object { $_ -match '"(task_complete|turn_aborted)"' } | ConvertFrom-Json |
                        Where-Object { $_.type -eq 'event_msg' -and $_.payload.type -in 'task_complete', 'turn_aborted' } | Select-Object -Last 1
                } catch {}   # a half-written line: look again in a second
            }
            if ($end) { $script:failed = "$($end.payload.error.message)" }
            elseif ($exited) { $script:failed = 'Codex closed before its turn ended'; return }
            elseif (((Get-Date) - $last).TotalMinutes -ge $QuietMinutes) { $script:hung = $true; return }
        }
    } finally { taskkill /PID $p.Id /T /F 2>&1 | Out-Null }
}

# Set $Model to one Xingchi serves, or to nothing if every known one has failed.
# Codex saves Xingchi's list at the start of each session, so after a leg that
# failed on a withdrawn model (Xingchi swaps Sol, Astra and others) the list names
# the new one. Names end up on a command line: accept plain ones only.
$gone = @()
function Select-Model {
    $listed = try { (Read-Text "$codexHome\models_cache.json" | ConvertFrom-Json).models.slug } catch {}
    $wanted = @($Model, 'gpt-6.1-sol', 'gpt-6.3-astra')
    $script:Model = @(@($wanted | Where-Object { $_ -in $listed }) + $listed + $wanted) |
        Where-Object { $_ -match '^[\w.-]+$' -and $_ -notin $gone } | Select-Object -First 1
}
Select-Model

if ($Window) {
    # The task is in .relay/, so the new window just continues it.
    # Launch through WMI, not as a child of this shell: agent apps (Antigravity,
    # Codex) run each command in a job object and kill its whole process tree
    # when the command ends, which used to take the relay window with it.
    # No -NoExit: the window closes itself when the relay ends; the report stays in .relay/.
    $cmd = "powershell -NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Effort $Effort -MaxLegs $MaxLegs -Model $Model -QuietMinutes $QuietMinutes -InWindow"
    $r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -ErrorAction SilentlyContinue `
        -Arguments @{ CommandLine = $cmd; CurrentDirectory = $work
            ProcessStartupInformation = New-CimInstance -ClassName Win32_ProcessStartup -ClientOnly -Property @{ ShowWindow = [uint16]7 } }   # 7: minimized, keeps focus where it is
    if ($r -and $r.ReturnValue -eq 0) { $id = $r.ProcessId } else {
        Write-Warning 'WMI launch failed; using Start-Process, so the window may close when this shell does.'
        $id = (Start-Process powershell -WorkingDirectory $work -PassThru -WindowStyle Minimized -ArgumentList @(
            '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"", '-Effort', $Effort, '-MaxLegs', $MaxLegs, '-Model', $Model, '-QuietMinutes', $QuietMinutes, '-InWindow')).Id
    }
    # Say "running" only once the new window has really entered its loop.
    for ($i = 0; $i -lt 30 -and (Get-RelayPid $dir) -ne $id; $i++) { Start-Sleep 1 }
    if ((Get-RelayPid $dir) -ne $id) { Write-Error "The relay window (pid $id) did not start. Run relay without -Window to see why."; exit 1 }
    Write-Host "relay: RUNNING in its own window (pid $id), folder $work"
    Write-Host "Wait for it and get the report with: relay -Wait -Minutes 30   (run in that folder)"
    exit 0
}

# The prompt is one ASCII line on a command line, so the rules and the task travel as files.
$protocol = @'
You are a worker leg of a relay, doing one sub-task for a supervising agent who will review your diff. Rules:
- This session is cut off after about 100 model requests (every tool call is one), possibly mid-step, with no warning. The next leg sees only the files and .relay/HANDOFF.md.
- Start by reading .relay/TASK.md and .relay/HANDOFF.md (if it exists), plus `git status` and `git log --oneline -5` in a git repo. Never redo finished work.
- Do only what TASK.md asks. Anything else you notice goes into HANDOFF.md under "Notes for supervisor", not into code.
- Meet the intent of TASK.md, not just the wording of a target or check. Never make one pass by hiding, skipping, special-casing or weakening something (e.g. hiding a button so a row fits). If the goal cannot be met honestly, say so under "Notes for supervisor".
- After every meaningful step (files changed, test run, commit, decision), rewrite .relay/HANDOFF.md: done, next (concrete), gotchas. At most 40 lines.
- Write every text file as UTF-8. Windows PowerShell 5.1 Set-Content, Out-File and > write ANSI or UTF-16 and turn Vietnamese into "?": use -Encoding utf8 or [IO.File]::WriteAllText.
- In a git repo, commit each working checkpoint.
- If .relay/CHECK_CMD exists, it is the acceptance check (a PowerShell command). It must pass, but passing it alone is not done. Never edit the files it runs unless TASK.md says so: put extra tests in new files.
- Also run the tests of code that depends on what you changed, not only the check.
- Look at every screenshot or image you make (open it with your image viewing tool) before you claim anything about it.
- Call a failure pre-existing or unrelated only after showing it also fails at the commit in .relay/BASE.
- Stop every background process you start (a web server, a watcher) as soon as you are done with it.
- gh and git work directly in this shell; no proxy tricks needed.
- You are already inside relay: never run `relay` yourself.
- Before you finish, list under "Done when" in HANDOFF.md each requirement of TASK.md with its evidence (file, command and result). No evidence, not done.
- When the sub-task is done and verified, make the first line of .relay/HANDOFF.md exactly: STATUS: DONE
- If only the supervisor or user can decide something, make the first line: STATUS: BLOCKED: <question>   and stop.
'@

function Read-Handoff { if (Test-Path $handoff) { Get-Content $handoff -Raw -Encoding UTF8 } else { '' } }

# Run the acceptance check ourselves: the report must not rest on the worker's word.
function Invoke-Check {
    $cmd = Read-Text (Join-Path $dir 'CHECK_CMD')
    if (-not $cmd) { return }
    Write-Host "relay: running check: $cmd"
    $wrapped = "$cmd`nif (-not `$?) { exit [Math]::Max(1, [int]`$LASTEXITCODE) }"
    $enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($wrapped))
    Push-Location $work
    $out = (powershell -NoProfile -ExecutionPolicy Bypass -EncodedCommand $enc 2>&1 | ForEach-Object { "$_" }) -join "`n"
    $code = $LASTEXITCODE
    Pop-Location
    $tail = ($out -split "`r?`n" | Select-Object -Last 60) -join "`n"
    [IO.File]::WriteAllText((Join-Path $dir 'CHECK.txt'), "exit=$code`n$tail", $utf8)
}

function Stop-Relay($result) {
    [IO.File]::WriteAllText((Join-Path $dir 'RESULT'), $result, $utf8)
    if ($result -like 'DONE*') { Invoke-Check }
    Remove-Item $running -ErrorAction SilentlyContinue
    Write-Host ''
    Show-Report $dir
    exit (Get-ExitCode $dir)
}

function Stop-IfEnded {
    $first = ((Read-Handoff) -split "`r?`n")[0].TrimStart([char]0xFEFF)
    if ($first -match '^STATUS:\s*DONE') { Stop-Relay 'DONE' }
    if ($first -match '^STATUS:\s*(BLOCKED.*)') { Stop-Relay $Matches[1] }
}

$stall = 0; $refusals = @()
"$PID|starting|$(Get-Date -Format s)" | Set-Content $running
try {
for ($leg = 1; $leg -le $MaxLegs; $leg++) {
    Stop-IfEnded
    $before = Read-Handoff

    Write-Host "`n===== relay leg $leg / $MaxLegs =====" -ForegroundColor Cyan
    "$PID|leg $leg/$MaxLegs on $Model|since $(Get-Date -Format s)" | Set-Content $running
    $modelsFile = Join-Path $dir 'MODELS'
    if (((Read-Text $modelsFile) -split "`r?`n")[-1] -ne $Model) { Add-Content $modelsFile $Model }
    [IO.File]::WriteAllText((Join-Path $dir 'PROTOCOL.md'), $protocol, $utf8)
    Invoke-Worker 'Read .relay/PROTOCOL.md and follow it exactly.'

    if ($hung) { Write-Host "relay: nothing recorded for $QuietMinutes minutes, closed this session" -ForegroundColor Yellow }
    if ($failed) { Write-Host "relay: $failed" -ForegroundColor Yellow }
    $ended = (Read-Handoff) -match '^\uFEFF?STATUS:\s*(DONE|BLOCKED)'
    if (-not $ended -and $failed -match 'status 40[13]') { Stop-Relay "REFUSED: [$Model] $failed" }    # dead key, or client not allowed
    if (-not $ended -and $failed -match 'status 404|not supported') {
        $gone += $Model; $refusals += "[$Model] $failed"
        Select-Model
        if (-not $Model) { Stop-Relay ('REFUSED: ' + ($refusals -join ' ')) }
    } elseif ($hung -or $failed -or (Read-Handoff) -eq $before) {
        if ((Read-Handoff) -eq $before) { $stall++ } else { $stall = 0 }
        if ($stall -ge 2) { Stop-Relay "STALLED: 2 legs in a row changed nothing. $failed".Trim() }
        if (-not $NoPause) { Start-Sleep 15 }      # likely a network/gateway hiccup; give it a moment
        Select-Model
    } else { $stall = 0; $gone = @(); $refusals = @() }
}
Stop-IfEnded      # the last leg allowed may have finished the job
Stop-Relay "MAXLEGS: $MaxLegs legs without STATUS: DONE"
} finally { Remove-Item $running -ErrorAction SilentlyContinue }   # also runs on exit or Ctrl+C

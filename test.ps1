<#
test.ps1 - checks relay's loop with a fake `opencode`, so it costs no requests.

  powershell -ExecutionPolicy Bypass -File test.ps1
#>
$relay = Join-Path $PSScriptRoot 'relay.ps1'
$env:XINGCHI_API_KEY = 'test-key'
$script:fails = 0
function Check($name, $ok) {
    if ($ok) { Write-Host "ok   $name" } else { Write-Host "FAIL $name" -ForegroundColor Red; $script:fails++ }
}

# Fake opencode, found by relay.ps1 before the real one: each call is one leg,
# runs $global:onLeg (the "work") and writes $global:plan[leg] as HANDOFF.md
# ($null = the leg writes nothing).
function opencode {
    $prompt = "$input"
    $global:LASTEXITCODE = 0
    if ($global:gone -and "$args" -match $global:gone) {     # Xingchi no longer serves this model
        $global:LASTEXITCODE = 1; if ($prompt -ne 'Reply with only: ok') { $global:legs++ }
        return "Error: Model `"$global:gone`" is not supported by any configured account in this group"
    }
    if ($prompt -eq 'Reply with only: ok') {                # relay's one question before a run
        if ($global:refuse) { $global:LASTEXITCODE = 1; return '> build', "$([char]27)[91mError: $([char]27)[0m$global:refuse" }
        return 'ok'
    }
    $global:legs++; $global:sawArgs = "$args"
    $dir = (Get-Location).Path
    $global:sawRunning = Get-Content (Join-Path $dir '.relay\RUNNING') -ErrorAction SilentlyContinue
    if ($global:onLeg) { & $global:onLeg $dir }
    $text = $global:plan[$global:legs - 1]
    if ($text) { [IO.File]::WriteAllText((Join-Path $dir '.relay\HANDOFF.md'), $text) }
}
function Invoke-RestMethod { [pscustomobject]@{ data = @($global:listed | ForEach-Object { [pscustomobject]@{ id = $_ } }) } }   # Xingchi's /v1/models
function Invoke-Relay($plan, [hashtable]$relayArgs) {
    $global:plan = $plan; $global:legs = 0
    & $relay @relayArgs -NoPause *> $null
    $LASTEXITCODE
}

$tmp = Join-Path ([IO.Path]::GetTempPath()) ('relay-test-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
New-Item -ItemType Directory $tmp | Out-Null
Push-Location $tmp
try {
    git init -q
    git -c user.name=t -c user.email=t@t commit -q --allow-empty -m init
    $vi = "S$([char]0x1EED)a l$([char]0x1ED7)i $([char]0x0111)$([char]0x0103)ng nh$([char]0x1EAD)p"   # "Sua loi dang nhap" with Vietnamese marks

    $code = Invoke-Relay @("STATUS: IN PROGRESS`nstep 1 done", 'STATUS: DONE') @{ Task = $vi }
    Check 'two legs, then DONE exits 0' ($code -eq 0 -and $global:legs -eq 2)
    Check 'each leg is a fresh private opencode session' ($global:sawArgs -match '--standalone' -and $global:sawArgs -match 'xingchiapi/gpt-6.1-sol#high' -and $global:sawArgs -notmatch '--continue|--session')
    Check 'Vietnamese task saved intact as UTF-8' ([IO.File]::ReadAllText("$tmp\.relay\TASK.md") -eq $vi)
    Check '.relay/ stays out of git' (-not (git status --porcelain))
    Check 'RUNNING names the pid and leg during a leg' ($global:sawRunning -like "$PID|leg 2/*")
    Check 'RUNNING is removed when relay ends' (-not (Test-Path "$tmp\.relay\RUNNING"))
    Check '-Status says FINISHED: DONE after the end' ((& $relay -Status 6>&1 | Out-String) -match 'worker says DONE')

    # Another live relay in this folder: refuse to start, keep its task.
    $busy = Start-Process powershell -ArgumentList '-NoProfile', '-Command', 'Start-Sleep 60' -WindowStyle Hidden -PassThru
    "$($busy.Id)|leg 3/30|now" | Set-Content "$tmp\.relay\RUNNING"
    Check '-Status says RUNNING for a live relay' ((& $relay -Status 6>&1 | Out-String) -match "RUNNING \(pid $($busy.Id)")
    $t = Get-Date
    $report = & $relay -Wait -Minutes 0.05 6>&1 | Out-String
    Check '-Wait gives up after -Minutes with exit 3' ($LASTEXITCODE -eq 3 -and $report -match 'RUNNING' -and ((Get-Date) - $t).TotalSeconds -lt 20)
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'second task' }
    Check 'second relay in the same folder is refused' ($code -eq 1 -and $global:legs -eq 0 -and [IO.File]::ReadAllText("$tmp\.relay\TASK.md") -eq $vi)
    Stop-Process -Id $busy.Id -Force; Remove-Item "$tmp\.relay\RUNNING"

    [IO.File]::WriteAllText("$tmp\.relay\HANDOFF.md", 'STATUS: IN PROGRESS')
    $code = Invoke-Relay @('STATUS: DONE') @{}
    Check 'relay with no task continues the saved one' ($code -eq 0 -and $global:legs -eq 1)

    $code = Invoke-Relay @('STATUS: BLOCKED: which database?') @{ Task = 'task b' }
    Check 'BLOCKED exits 2 after one leg' ($code -eq 2 -and $global:legs -eq 1)
    $report = & $relay -Wait 6>&1 | Out-String
    Check '-Wait reports the question, exit 2' ($LASTEXITCODE -eq 2 -and $report -match 'FINISHED: BLOCKED: which database\?')

    # -Check: relay runs it itself once the worker says DONE, and reports what changed.
    $global:onLeg = { param($d) Set-Content "$d\ok.txt" 'ok'; git -C $d add ok.txt; git -C $d -c user.name=t -c user.email=t@t commit -q -m 'add ok' }
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'make ok.txt'; Check = 'if (-not (Test-Path ok.txt)) { exit 1 }' }
    $global:onLeg = $null
    $report = & $relay -Wait 6>&1 | Out-String
    Check '-Check passes: exit 0, -Wait exit 0' ($code -eq 0 -and $LASTEXITCODE -eq 0)
    Check 'report: result, check, commits, diff since base' ($report -match 'worker says DONE' -and $report -match 'check: PASSED' -and $report -match 'add ok' -and $report -match 'ok\.txt\s+\|\s+1 \+')

    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'claims done'; Check = 'if (-not (Test-Path missing.txt)) { "missing.txt not found"; exit 3 }' }
    $report = & $relay -Wait 6>&1 | Out-String
    Check 'worker says DONE, check fails: exit 1 with its output' ($code -eq 1 -and $LASTEXITCODE -eq 1 -and $report -match 'check: FAILED \(exit=3\)' -and $report -match 'missing.txt not found')
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'claims done'; Check = 'Get-Item nope.txt' }
    Check 'a failing cmdlet as the check counts as failed' ($code -eq 1)

    $global:refuse = 'official clients only'
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'refused' }
    $global:refuse = $null
    $report = & $relay -Wait 6>&1 | Out-String
    Check 'a refusal stops before any leg and is reported' ($code -eq 1 -and $global:legs -eq 0 -and $LASTEXITCODE -eq 1 -and $report -match 'FINISHED: REFUSED: \[gpt-6.1-sol\] Error: official clients only')

    # Xingchi swaps the model it serves.
    $global:gone = 'gpt-6.1-sol'
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'Sol gone' }
    Check 'Sol gone before the start: Astra does the work' ($code -eq 0 -and $global:legs -eq 1 -and $global:sawArgs -match 'xingchiapi/gpt-6.3-astra#high')
    $global:gone = 'sol|astra'; $global:listed = 'gpt-7-nova', 'bad" -name'
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'both gone' }
    Check 'both gone: a model Xingchi lists does the work' ($code -eq 0 -and $global:sawArgs -match 'xingchiapi/gpt-7-nova#high')
    $global:gone = $null; $global:listed = $null
    $global:onLeg = { $global:gone = 'gpt-6.1-sol' }         # leg 1 works on Sol, then Sol disappears
    $code = Invoke-Relay @("STATUS: IN PROGRESS`nhalf", $null, 'STATUS: DONE') @{ Task = 'swap midway' }
    $global:onLeg = $null; $global:gone = $null
    $report = & $relay -Wait 6>&1 | Out-String
    Check 'Sol gone midway: next leg continues on Astra, report names both' ($code -eq 0 -and $global:legs -eq 3 -and $report -match 'model: gpt-6.1-sol, then gpt-6.3-astra')
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'chosen'; Model = 'gpt-6.3-astra' }
    Check '-Model is tried first' ($code -eq 0 -and $global:sawArgs -match 'gpt-6.3-astra#high')

    # opencode hangs after its session died with the model.
    $global:onLeg = { if ($global:legs -eq 1) { [IO.File]::WriteAllText("$tmp\.relay\HANDOFF.md", "STATUS: IN PROGRESS`nhalf"); $global:gone = 'gpt-6.1-sol'; powershell -NoProfile -Command 'Start-Sleep 90' } }
    $t = Get-Date
    $code = Invoke-Relay @($null, 'STATUS: DONE') @{ Task = 'hangs'; QuietMinutes = 0.1 }
    $global:onLeg = $null; $global:gone = $null
    Check 'a silent session is closed, the next leg continues on a live model' ($code -eq 0 -and $global:legs -eq 2 -and $global:sawArgs -match 'gpt-6.3-astra#high' -and ((Get-Date) - $t).TotalSeconds -lt 60)

    $code = Invoke-Relay @($null, $null, $null) @{ Task = 'task c' }
    Check 'two idle legs stop with exit 1' ($code -eq 1 -and $global:legs -eq 2)

    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'task d'; Worktree = $true }
    $wt = Get-ChildItem (Split-Path $tmp) -Directory -Filter ((Split-Path $tmp -Leaf) + '-relay-*') | Select-Object -First 1
    Check '-Worktree runs in a new worktree' ($code -eq 0 -and $wt -and (Test-Path "$($wt.FullName)\.relay\TASK.md"))
    Check '-Worktree leaves the original folder alone' ([IO.File]::ReadAllText("$tmp\.relay\TASK.md") -eq 'task c')
    Check '-Worktree creates a relay-* branch' ([bool](git branch --list 'relay-*'))
} catch {
    Check "no crash ($_)" $false
} finally {
    Pop-Location
    if ($wt) { git -C $tmp worktree remove --force $wt.FullName 2>$null; Remove-Item -Recurse -Force $wt.FullName -ErrorAction SilentlyContinue }
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}

if ($script:fails) { Write-Host "$script:fails check(s) failed" -ForegroundColor Red; exit 1 }
Write-Host 'all checks passed'

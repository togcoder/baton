<#
test.ps1 - checks relay's loop with a fake Codex, so it costs no requests.

  powershell -ExecutionPolicy Bypass -File test.ps1
#>
$relay = Join-Path $PSScriptRoot 'relay.ps1'
$env:XINGCHI_API_KEY = 'test-key'
$env:TERM = 'dumb'                  # what agent apps give the commands they run
$env:CODEX_HOME = 'C:\my-own-codex'   # the user's own Codex
$script:fails = 0
function Check($name, $ok) {
    if ($ok) { Write-Host "ok   $name" } else { Write-Host "FAIL $name" -ForegroundColor Red; $script:fails++ }
}

# Fake Codex, in a relay home of its own: like the real one it records a session
# file and stays open after its turn, until relay closes it. Each working session
# is one leg: it runs onleg.ps1 (the "work") and writes plan\<leg>.md as HANDOFF.md
# (no file = the leg writes nothing).
$fake = Join-Path ([IO.Path]::GetTempPath()) ('relay-home-' + [guid]::NewGuid().ToString('N').Substring(0, 8))
$env:RELAY_HOME = $fake
New-Item -ItemType Directory "$fake\cli\node_modules\.bin", "$fake\plan" | Out-Null
Set-Content "$fake\cli\node_modules\.bin\codex.cmd" "@powershell -NoProfile -ExecutionPolicy Bypass -File `"$fake\codex.ps1`" %*" -Encoding ascii
Set-Content "$fake\codex.ps1" -Encoding ascii @'
if ($env:TERM -eq 'dumb') { exit 1 }    # the real one asks "Continue anyway?" and waits forever
$fake = $env:RELAY_HOME
$prompt = $args[-1]
$model = $args[[array]::IndexOf($args, '-m') + 1]
$session = "$env:CODEX_HOME\sessions\2026\12\31\$([guid]::NewGuid()).jsonl"
New-Item -ItemType Directory -Force (Split-Path $session) | Out-Null
function Record($type, $more) { Add-Content $session (@{ type = 'event_msg'; payload = @{ type = $type } + $more } | ConvertTo-Json -Compress -Depth 5) }
Record 'user_message' @{ message = $prompt }
Add-Content "$fake\prompts" $prompt
$gone = "$(Get-Content "$fake\gone" -ErrorAction SilentlyContinue)"      # Xingchi no longer serves these models
$refuse = "$(Get-Content "$fake\refuse" -ErrorAction SilentlyContinue)"  # or refuses the client or key
if (Test-Path "$fake\listed") {                                          # Codex keeps the provider's model list
    [IO.File]::WriteAllText("$env:CODEX_HOME\models_cache.json", (@{ models = @(Get-Content "$fake\listed" | ForEach-Object { @{ slug = "$_" } }) } | ConvertTo-Json -Depth 4))
}
$leg = 1 + [int]"$(Get-Content "$fake\legs")"
Set-Content "$fake\legs" $leg
Set-Content "$fake\args" "$args"
Copy-Item .relay\RUNNING "$fake\running"
if ($gone -and $model -match $gone) { $refuse = "unexpected status 404 Not Found: Model $model is not supported by any configured account in this group" }
if (-not $refuse) {
    if (Test-Path "$fake\onleg.ps1") { & "$fake\onleg.ps1" (Get-Location).Path $leg }
    if (Test-Path "$fake\plan\$leg.md") { Copy-Item "$fake\plan\$leg.md" .relay\HANDOFF.md }
}
Record 'task_complete' $(if ($refuse) { @{ error = @{ message = $refuse } } } else { @{ last_agent_message = 'ok' } })
Start-Sleep 120
'@
function Set-Fake($name, $value) { if ($value) { Set-Content "$fake\$name" "$value" -Encoding ascii } else { Remove-Item "$fake\$name" -ErrorAction SilentlyContinue } }

function Invoke-Relay($plan, [hashtable]$relayArgs) {
    Remove-Item "$fake\plan\*"; Set-Fake legs '0'; Set-Fake args ''; $n = 0
    foreach ($text in $plan) { $n++; if ($text) { [IO.File]::WriteAllText("$fake\plan\$n.md", $text) } }
    & $relay @relayArgs -NoPause *> $null
    $LASTEXITCODE
    $global:legs = [int](Get-Content "$fake\legs"); $global:sawArgs = "$(Get-Content "$fake\args" -ErrorAction SilentlyContinue)"
    $global:sawRunning = Get-Content "$fake\running" -ErrorAction SilentlyContinue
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
    Check 'each leg is a fresh Codex session with the chosen model and effort' ($global:sawArgs -match '-m gpt-6.1-sol -c model_reasoning_effort=high Read \.relay/PROTOCOL\.md' -and $global:sawArgs -notmatch 'resume|exec')
    Check 'workers have a Codex home of their own that trusts this repo' ((Get-Content "$fake\codex\config.toml" -Raw) -match 'base_url = "https://api.xingchiapi.com/v1"' -and (Get-Content "$fake\codex\config.toml" -Raw).Contains($tmp.ToLower().Replace('\', '\\')))
    Check 'the calling shell keeps its own CODEX_HOME and TERM' ($env:CODEX_HOME -eq 'C:\my-own-codex' -and $env:TERM -eq 'dumb')
    Check 'no session is left running' (-not (Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -like "*$fake\codex.ps1*" }))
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

    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'one leg'; MaxLegs = 1; Check = 'exit 0' }
    Check 'DONE in the last leg allowed counts, and is checked' ($code -eq 0 -and (Test-Path "$tmp\.relay\CHECK.txt"))

    $code = Invoke-Relay @('STATUS: BLOCKED: which database?') @{ Task = 'task b' }
    Check 'BLOCKED exits 2 after one leg' ($code -eq 2 -and $global:legs -eq 1)
    $report = & $relay -Wait 6>&1 | Out-String
    Check '-Wait reports the question, exit 2' ($LASTEXITCODE -eq 2 -and $report -match 'FINISHED: BLOCKED: which database\?')

    # -Check: relay runs it itself once the worker says DONE, and reports what changed.
    Set-Fake onleg.ps1 { param($d) Set-Content "$d\ok.txt" 'ok'; git -C $d add ok.txt; git -C $d -c user.name=t -c user.email=t@t commit -q -m 'add ok' }
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'make ok.txt'; Check = 'if (-not (Test-Path ok.txt)) { exit 1 }' }
    Set-Fake onleg.ps1
    $report = & $relay -Wait 6>&1 | Out-String
    Check '-Check passes: exit 0, -Wait exit 0' ($code -eq 0 -and $LASTEXITCODE -eq 0)
    Check 'report: result, check, commits, diff since base' ($report -match 'worker says DONE' -and $report -match 'check: PASSED' -and $report -match 'add ok' -and $report -match 'ok\.txt\s+\|\s+1 \+')

    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'claims done'; Check = 'if (-not (Test-Path missing.txt)) { "missing.txt not found"; exit 3 }' }
    $report = & $relay -Wait 6>&1 | Out-String
    Check 'worker says DONE, check fails: exit 1 with its output' ($code -eq 1 -and $LASTEXITCODE -eq 1 -and $report -match 'check: FAILED \(exit=3\)' -and $report -match 'missing.txt not found')
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'claims done'; Check = 'Get-Item nope.txt' }
    Check 'a failing cmdlet as the check counts as failed' ($code -eq 1)

    Set-Fake refuse 'unexpected status 403 Forbidden: official clients only'
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'refused' }
    Set-Fake refuse
    $report = & $relay -Wait 6>&1 | Out-String
    Check 'a refusal stops after one session and is reported' ($code -eq 1 -and $global:legs -eq 1 -and $LASTEXITCODE -eq 1 -and $report -match 'FINISHED: REFUSED: \[gpt-6.1-sol\] unexpected status 403 Forbidden: official clients only')

    # Xingchi swaps the model it serves.
    Set-Fake gone 'gpt-6.1-sol'
    $code = Invoke-Relay @($null, 'STATUS: DONE') @{ Task = 'Sol gone' }
    Check 'Sol gone, no list yet: Astra does the work' ($code -eq 0 -and $global:legs -eq 2 -and $global:sawArgs -match '-m gpt-6.3-astra ')
    Set-Fake gone 'sol|astra'; Set-Content "$fake\listed" 'bad" -name', 'gpt-7-nova'
    $code = Invoke-Relay @($null, 'STATUS: DONE') @{ Task = 'both gone' }
    Check 'both gone: the model in the list Codex just saved does the work' ($code -eq 0 -and $global:legs -eq 2 -and $global:sawArgs -match '-m gpt-7-nova ')
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'listed first' }
    Check 'the next job starts on the listed model at once' ($code -eq 0 -and $global:legs -eq 1 -and $global:sawArgs -match '-m gpt-7-nova ')
    Set-Fake gone 'gpt'
    $code = Invoke-Relay @() @{ Task = 'none left' }
    Check 'no model left: refused, each named once' ($code -eq 1 -and $global:legs -eq 3 -and [IO.File]::ReadAllText("$tmp\.relay\RESULT") -match 'REFUSED: \[gpt-7-nova\].*\[gpt-6.1-sol\].*\[gpt-6.3-astra\]')
    Set-Fake gone; Remove-Item "$fake\listed", "$fake\codex\models_cache.json"
    Set-Fake onleg.ps1 { Set-Content "$env:RELAY_HOME\gone" 'gpt-6.1-sol' }         # leg 1 works on Sol, then Sol disappears
    $code = Invoke-Relay @("STATUS: IN PROGRESS`nhalf", $null, 'STATUS: DONE') @{ Task = 'swap midway' }
    Set-Fake onleg.ps1; Set-Fake gone
    $report = & $relay -Wait 6>&1 | Out-String
    Check 'Sol gone midway: next leg continues on Astra, report names both' ($code -eq 0 -and $global:legs -eq 3 -and $report -match 'model: gpt-6.1-sol, then gpt-6.3-astra')
    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'chosen'; Model = 'gpt-6.3-astra' }
    Check '-Model is tried first' ($code -eq 0 -and $global:sawArgs -match '-m gpt-6.3-astra ')

    # A session goes silent halfway, and its model is gone.
    Set-Fake onleg.ps1 { param($d, $leg) if ($leg -eq 1) { [IO.File]::WriteAllText("$d\.relay\HANDOFF.md", "STATUS: IN PROGRESS`nhalf"); Set-Content "$env:RELAY_HOME\gone" 'gpt-6.1-sol'; Start-Sleep 90 } }
    $t = Get-Date
    $code = Invoke-Relay @($null, $null, 'STATUS: DONE') @{ Task = 'hangs'; QuietMinutes = 0.1 }
    Set-Fake onleg.ps1; Set-Fake gone
    Check 'a silent session is closed, the next leg continues on a live model' ($code -eq 0 -and $global:legs -eq 3 -and $global:sawArgs -match '-m gpt-6.3-astra ' -and ((Get-Date) - $t).TotalSeconds -lt 60)

    $code = Invoke-Relay @($null, $null, $null) @{ Task = 'task c' }
    Check 'two idle legs stop with exit 1' ($code -eq 1 -and $global:legs -eq 2)

    $code = Invoke-Relay @('STATUS: DONE') @{ Task = 'task d'; Worktree = $true }
    $wt = Get-ChildItem "$fake\worktrees" -Directory -Filter ((Split-Path $tmp -Leaf) + '-relay-*') | Select-Object -First 1
    Check '-Worktree runs in a new worktree, in relay''s own folder' ($code -eq 0 -and $wt -and (Test-Path "$($wt.FullName)\.relay\TASK.md"))
    Check '-Worktree leaves the original folder alone' ([IO.File]::ReadAllText("$tmp\.relay\TASK.md") -eq 'task c')
    Check 'every session was real work, never a test question' (-not (Get-Content "$fake\prompts" | Where-Object { $_ -notlike 'Read .relay/PROTOCOL.md*' }))
    Check '-Worktree creates a relay-* branch' ([bool](git branch --list 'relay-*'))
} catch {
    Check "no crash ($_)" $false
} finally {
    Pop-Location
    if ($wt) { git -C $tmp worktree remove --force $wt.FullName 2>$null; Remove-Item -Recurse -Force $wt.FullName -ErrorAction SilentlyContinue }
    Remove-Item -Recurse -Force $tmp, $fake -ErrorAction SilentlyContinue
}

if ($script:fails) { Write-Host "$script:fails check(s) failed" -ForegroundColor Red; exit 1 }
Write-Host 'all checks passed'

<#
test.ps1 - checks relay's loop with a fake `codex`, so it costs no requests.

  powershell -ExecutionPolicy Bypass -File test.ps1
#>
$relay = Join-Path $PSScriptRoot 'relay.ps1'
$env:XINGCHI_API_KEY = 'test-key'
$script:fails = 0
function Check($name, $ok) {
    if ($ok) { Write-Host "ok   $name" } else { Write-Host "FAIL $name" -ForegroundColor Red; $script:fails++ }
}

# Fake codex, found by relay.ps1 before the real one: each call is one leg and
# writes $global:plan[leg] as HANDOFF.md ($null = the leg writes nothing).
function codex {
    $global:legs++
    $dir = $args[[array]::IndexOf($args, '-C') + 1]
    $text = $global:plan[$global:legs - 1]
    if ($text) { [IO.File]::WriteAllText((Join-Path $dir '.relay\HANDOFF.md'), $text) }
}
function Invoke-Relay($plan, [hashtable]$relayArgs) {
    $global:plan = $plan; $global:legs = 0
    & $relay @relayArgs *> $null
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
    Check 'Vietnamese task saved intact as UTF-8' ([IO.File]::ReadAllText("$tmp\.relay\TASK.md") -eq $vi)
    Check '.relay/ stays out of git' (-not (git status --porcelain))

    [IO.File]::WriteAllText("$tmp\.relay\HANDOFF.md", 'STATUS: IN PROGRESS')
    $code = Invoke-Relay @('STATUS: DONE') @{}
    Check 'relay with no task continues the saved one' ($code -eq 0 -and $global:legs -eq 1)

    $code = Invoke-Relay @('STATUS: BLOCKED: which database?') @{ Task = 'task b' }
    Check 'BLOCKED exits 2 after one leg' ($code -eq 2 -and $global:legs -eq 1)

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

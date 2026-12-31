<#
install.ps1 - set up relay on this Windows machine.

  powershell -ExecutionPolicy Bypass -File install.ps1

Copies relay.ps1 to ~\.local\bin (added to PATH if missing), puts the newest
Codex for the workers in ~\.relay\cli (your own Codex is not touched), saves the
Xingchi key as the user variable XINGCHI_API_KEY, and writes relay-rule.md into the
global rule file of each agent app found on this machine. Safe to run again:
it replaces its own earlier rule block instead of adding a second one.
#>
param([string]$Key)
$ErrorActionPreference = 'Stop'
$utf8 = New-Object System.Text.UTF8Encoding $false

# 1. The relay command.
$bin = Join-Path $HOME '.local\bin'
New-Item -ItemType Directory -Force $bin | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'relay.ps1') $bin -Force
$userPath = "$([Environment]::GetEnvironmentVariable('Path', 'User'))"
if (($userPath -split ';') -notcontains $bin) {
    [Environment]::SetEnvironmentVariable('Path', ($userPath.TrimEnd(';') + ";$bin").TrimStart(';'), 'User')
    Write-Host "Added $bin to PATH (takes effect in new terminals)."
}
Write-Host "relay installed: $bin\relay.ps1"

# 2. The Xingchi key, kept out of every file.
if (-not $Key) { $Key = [Environment]::GetEnvironmentVariable('XINGCHI_API_KEY', 'User') }
if (-not $Key) { $Key = Read-Host 'Xingchi API key (sk-...)' }
if (-not $Key) { throw 'No key given.' }
[Environment]::SetEnvironmentVariable('XINGCHI_API_KEY', $Key.Trim(), 'User')
Write-Host 'Key saved in the user variable XINGCHI_API_KEY.'

# 3. The rule block, for each agent app that exists on this machine.
$rule = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'relay-rule.md'), $utf8)
foreach ($f in '.codex\AGENTS.md', '.gemini\GEMINI.md', '.dsh\AGENTS.md', '.config\opencode\AGENTS.md', '.claude\CLAUDE.md') {
    $p = Join-Path $HOME $f
    if (-not (Test-Path (Split-Path $p))) { continue }
    $old = if (Test-Path $p) { [IO.File]::ReadAllText($p, $utf8) } else { '' }
    # Our block is always last and its heading starts "## Xingchi" (older versions too): replace it.
    $m = [regex]::Match($old, '(?m)^## Xingchi')
    if ($m.Success) { $old = $old.Substring(0, $m.Index) }
    $new = if ($old.Trim()) { $old.TrimEnd() + "`n`n" + $rule } else { $rule }
    [IO.File]::WriteAllText($p, $new, $utf8)
    Write-Host "Rule written: $p"
}

# 4. What relay needs to run.
if (Get-Command npm -ErrorAction SilentlyContinue) {
    $ErrorActionPreference = 'Continue'      # npm writes notices to stderr
    npm install --prefix "$HOME\.relay\cli" --no-audit --no-fund --loglevel error '@openai/codex@latest' | Out-Null
    if ($LASTEXITCODE -eq 0) { Write-Host "Codex for the workers: $(& "$HOME\.relay\cli\node_modules\.bin\codex.cmd" --version)" }
    else { Write-Warning 'npm could not install Codex for the workers; if a worker is running, wait for it and run this again.' }
} else { Write-Warning 'npm not found; it installs the Codex the workers run in. Install it: winget install OpenJS.NodeJS.LTS, then run this again.' }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Write-Warning 'git not found. Install it: winget install Git.Git' }
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { Write-Warning 'gh not found (only needed for GitHub work): winget install GitHub.cli, then gh auth login' }
$policy = 'MachinePolicy', 'UserPolicy', 'CurrentUser', 'LocalMachine' |
    ForEach-Object { Get-ExecutionPolicy -Scope $_ } | Where-Object { $_ -ne 'Undefined' } | Select-Object -First 1
if (-not $policy -or $policy -in 'Restricted', 'AllSigned') {
    Write-Warning "PowerShell blocks local scripts here, so 'relay' will not run. Allow them with: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned"
}
Write-Host 'Done. In a new agent chat, ask it to delegate ("giao cho xingchi ...") when you want a worker.'

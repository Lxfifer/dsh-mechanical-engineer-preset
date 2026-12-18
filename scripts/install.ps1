<#
.SYNOPSIS
    Safe Windows installer/checker for the DSH mechanical design preset and its skills.
.DESCRIPTION
    Copies the 14 bundled skills into the user's DSH skills directory. Existing
    folders are moved to <destination parent>\skill-backups\<timestamp>\ as
    <name>.bak-<timestamp>, outside the scanned skills directory. It never edits
    DSH profile config or MCP servers automatically. The bundle itself must be
    registered from DSH (for example with plugin_manager install_bundle <repo path>).
.PARAMETER Destination
    Skills directory. Default: $HOME\.dsh\skills
.PARAMETER CheckOnly
    Validate prerequisites/repository without copying anything.
.PARAMETER SkillsOnly
    Copy skills only; do not print bundle registration next steps.
.PARAMETER InstallDeps
    Create a virtual environment and pip install the selected requirements groups.
.PARAMETER VenvPath
    Virtual environment path used with -InstallDeps.
.PARAMETER Extras
    Comma-separated requirement groups: core,thermal,cad,fea,dev (default core).
.PARAMETER Python
    Optional Python 3.10-3.12 executable to use.
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -CheckOnly
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -InstallDeps -Extras core,thermal,cad
#>
[CmdletBinding()]
param(
    [string]$Destination = (Join-Path $HOME ".dsh\skills"),
    [switch]$SkillsOnly,
    [switch]$CheckOnly,
    [switch]$InstallDeps,
    [string]$VenvPath = (Join-Path $HOME ".dsh\cad-tools\venv-mech"),
    [string]$Extras = "core",
    [string]$Python = ""
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$src = Join-Path $repoRoot "skills"
$expectedSkills = @(
    "mechanical-cad-engineering", "machine-element-sizing", "tolerance-stackup",
    "quick-fea", "material-selection", "thermal-fluids-calc", "linkage-synthesis",
    "parametric-part-cad", "sketch-to-cad", "drawing-gdt-review", "dfm-review",
    "design-review-package", "engineering-calc-report", "mechanical-teardown"
)

function Test-Repo {
    if (-not (Test-Path -LiteralPath $src -PathType Container)) { throw "skills directory not found: $src" }
    foreach ($f in @("package.json", "cordis.patch.yml", "requirements\core.txt", "README.md")) {
        if (-not (Test-Path -LiteralPath (Join-Path $repoRoot $f) -PathType Leaf)) { throw "repository file missing: $f" }
    }
    $missing = @()
    foreach ($name in $expectedSkills) {
        if (-not (Test-Path -LiteralPath (Join-Path $src (Join-Path $name "SKILL.md")) -PathType Leaf)) { $missing += $name }
    }
    if ($missing.Count -gt 0) { throw "skills missing SKILL.md: $($missing -join ', ')" }
    Write-Host "[OK] Repository structure: $($expectedSkills.Count) skills, package.json, cordis.patch.yml"
}

function Find-SupportedPython {
    $candidates = @()
    if ($Python) {
        $candidates += ,@($Python, @())
    } else {
        $pyCmd = Get-Command py -ErrorAction SilentlyContinue
        if ($pyCmd) {
            foreach ($v in @("3.11", "3.12", "3.10")) { $candidates += ,@("py", @("-$v")) }
        }
        foreach ($name in @("python", "python3")) {
            if (Get-Command $name -ErrorAction SilentlyContinue) { $candidates += ,@($name, @()) }
        }
    }
    foreach ($cand in $candidates) {
        $cmd = $cand[0]; $prefix = $cand[1]
        try {
            $probe = & $cmd @prefix -c "import sys; print(sys.executable); print('%d.%d' % sys.version_info[:2])" 2>$null
            if ($LASTEXITCODE -ne 0 -or -not $probe -or $probe.Count -lt 2) { continue }
            $ver = ($probe[1] | Out-String).Trim()
            if ($ver -in @("3.10", "3.11", "3.12")) {
                return @{ Exe = ($probe[0] | Out-String).Trim(); Version = $ver }
            }
        } catch { continue }
    }
    return $null
}

Write-Host "Mechanical design preset installer (repository: $repoRoot)"
Test-Repo
$pyInfo = Find-SupportedPython
if (-not $pyInfo) {
    Write-Error "No supported Python (3.10-3.12) found. Install Python 3.11/3.12 or pass -Python <path>."
    exit 1
}
Write-Host "[OK] Python $($pyInfo.Version): $($pyInfo.Exe)"
$node = Get-Command node -ErrorAction SilentlyContinue
if ($node) { Write-Host "[OK] Node.js found: $($node.Source)" } else { Write-Host "[WARN] Node.js not found (optional for Python calculators; some MCP tools need Node.js)." }
if ($CheckOnly) {
    Write-Host "Check-only completed; nothing was copied or installed."
    exit 0
}

if ($InstallDeps) {
    $allowed = @("core", "thermal", "cad", "fea", "dev")
    $groups = @($Extras.Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    if ($groups.Count -eq 0) { throw "-Extras must name at least one group: $($allowed -join ', ')" }
    foreach ($g in $groups) {
        if ($g -notin $allowed) { throw "Unknown requirements group '$g'. Allowed: $($allowed -join ', ')" }
        if (-not (Test-Path -LiteralPath (Join-Path $repoRoot "requirements\$g.txt") -PathType Leaf)) { throw "requirements\$g.txt missing" }
    }
    if (-not (Test-Path -LiteralPath $VenvPath)) {
        Write-Host "Creating virtual environment: $VenvPath"
        & $pyInfo.Exe -m venv $VenvPath
        if ($LASTEXITCODE -ne 0) { throw "venv creation failed" }
    }
    $venvPython = Join-Path $VenvPath "Scripts\python.exe"
    if (-not (Test-Path -LiteralPath $venvPython)) { throw "venv Python not found: $venvPython" }
    & $venvPython -m pip install --upgrade pip
    foreach ($g in $groups) {
        Write-Host "Installing requirements\$g.txt ..."
        & $venvPython -m pip install -r (Join-Path $repoRoot "requirements\$g.txt")
        if ($LASTEXITCODE -ne 0) { throw "pip install failed for group $g" }
    }
    Write-Host "[OK] Calculation environment ready: $venvPython"
    Write-Host "Set MECH_PYTHON=$venvPython for your DSH user/process environment."
}

$destRoot = [System.IO.Path]::GetFullPath($Destination)
if ($destRoot -eq $src) { throw "Destination must not be the repository's source skills directory." }
New-Item -ItemType Directory -Force -Path $destRoot | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$installed = 0
$backupRoot = Join-Path (Join-Path (Split-Path -Parent $destRoot) "skill-backups") $stamp
$backups = 0
Write-Host "Source:      $src"
Write-Host "Destination: $destRoot"

foreach ($name in $expectedSkills) {
    $sourceDir = Join-Path $src $name
    $target = Join-Path $destRoot $name
    $backup = $null
    if (Test-Path -LiteralPath $target) {
        if (-not (Test-Path -LiteralPath $backupRoot -PathType Container)) {
            New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null
        }
        $backup = Join-Path $backupRoot ($name + ".bak-" + $stamp)
        $n = 1
        while (Test-Path -LiteralPath $backup) { $backup = Join-Path $backupRoot ($name + ".bak-" + $stamp + "-" + $n); $n++ }
        Move-Item -LiteralPath $target -Destination $backup
        $backups++
        Write-Host "Backup  $name -> $(Split-Path -Leaf $backup)"
    }
    try {
        Copy-Item -LiteralPath $sourceDir -Destination $target -Recurse -Force
        $installed++
        Write-Host "Install $name"
    } catch {
        if ($backup -and (Test-Path -LiteralPath $backup) -and -not (Test-Path -LiteralPath $target)) {
            Move-Item -LiteralPath $backup -Destination $target
        }
        throw "failed to install ${name}: $_"
    }
}
Write-Host ""
Write-Host "[OK] Installed $installed/$($expectedSkills.Count) skills to $destRoot"
if ($backups -gt 0) { Write-Host "Backups: $backups old skill folder(s) moved to $backupRoot (outside the skills directory)" }
if (-not $SkillsOnly) {
    Write-Host "Bundle: in DSH use plugin_manager action=install_bundle target=`"$repoRoot`""
    Write-Host "        (or DSH local bundle UI), then restart/open a NEW session and select the mechanical-engineer preset."
}
Write-Host "Next: set MECH_PYTHON to a Python 3.10-3.12 environment; open a NEW DSH session."
Write-Host "Verify: & '$($pyInfo.Exe)' `"$repoRoot\scripts\doctor.py`""

<#
.SYNOPSIS
    Copy the bundled DSH/Agent Skills to the user's DSH skills directory.
.DESCRIPTION
    Installs all skill folders from <repo>/skills into $HOME\.dsh\skills.
    An existing skill folder is renamed to <name>.bak-<timestamp> before copy.
.PARAMETER Destination
    Target skills directory. Defaults to "$HOME\.dsh\skills".
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\scripts\install-skills.ps1
#>
param(
    [string]$Destination = (Join-Path $HOME ".dsh\skills")
)

$ErrorActionPreference = "Stop"
$source = (Resolve-Path (Join-Path $PSScriptRoot "..\skills")).Path
$destRoot = [System.IO.Path]::GetFullPath($Destination)
New-Item -ItemType Directory -Force -Path $destRoot | Out-Null

Write-Host "Source:      $source"
Write-Host "Destination: $destRoot"
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$count = 0

Get-ChildItem -LiteralPath $source -Directory | Sort-Object Name | ForEach-Object {
    if (-not (Test-Path -LiteralPath (Join-Path $_.FullName "SKILL.md") -PathType Leaf)) {
        Write-Warning "Skipped $($_.Name): SKILL.md not found"
        return
    }
    $target = Join-Path $destRoot $_.Name
    if (Test-Path -LiteralPath $target) {
        $backup = Join-Path $destRoot ($_.Name + ".bak-" + $stamp)
        Write-Host "Backup existing $($_.Name) -> $(Split-Path -Leaf $backup)"
        Move-Item -LiteralPath $target -Destination $backup
    }
    Copy-Item -LiteralPath $_.FullName -Destination $target -Recurse -Force
    Write-Host "Installed $($_.Name)"
    $count++
}

Write-Host ""
Write-Host "Done. Installed $count skill(s)."
Write-Host "Open a new DeepSeek Harness session so the skill catalog is rescanned."

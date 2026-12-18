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

# Compatibility wrapper: the maintained implementation is scripts/install.ps1.
& (Join-Path $PSScriptRoot "install.ps1") -Destination $Destination -SkillsOnly
exit $LASTEXITCODE

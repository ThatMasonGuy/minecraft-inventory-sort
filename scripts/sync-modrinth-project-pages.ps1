# Isolated rollout branch: reuse the established, manually dispatched Modrinth
# project page sync, but write only copy. Do not merge this overlay into main.
param(
    [switch]$DryRun,
    [switch]$ReplaceGallery
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ($ReplaceGallery) { throw 'Gallery replacement is disabled on this copy-only rollout branch.' }
$sync = Join-Path $PSScriptRoot 'modrinth-copy-rollout/sync-copy.py'
if ($DryRun) {
    python3 $sync
} else {
    python3 $sync --apply
}
if ($LASTEXITCODE -ne 0) { throw "Modrinth copy sync exited $LASTEXITCODE." }

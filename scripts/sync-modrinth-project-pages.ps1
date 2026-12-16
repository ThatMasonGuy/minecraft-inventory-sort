# Isolated rollout branch. Do not merge into main.
param(
    [switch]$DryRun,
    [switch]$ReplaceGallery
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# The legacy workflow passes switches via an array splat. Read the event
# inputs directly on Actions so a preview can never be interpreted as live.
$apply = $false
if ($env:GITHUB_ACTIONS -eq 'true') {
    if ($env:GITHUB_EVENT_NAME -ne 'workflow_dispatch' -or -not $env:GITHUB_EVENT_PATH) {
        throw 'Only manual workflow dispatch is supported.'
    }
    $event = Get-Content -LiteralPath $env:GITHUB_EVENT_PATH -Raw | ConvertFrom-Json
    $dry = [string]$event.inputs.dry_run
    $replace = [string]$event.inputs.replace_gallery
    if ($replace -ne 'false' -or $dry -notin @('true','false')) {
        throw 'The run must explicitly select a mode and leave gallery replacement off.'
    }
    $apply = $dry -eq 'false'
} elseif ($ReplaceGallery) {
    throw 'Gallery replacement is disabled on this copy-only rollout branch.'
}
$sync = Join-Path $PSScriptRoot 'modrinth-copy-rollout/sync-copy.py'
if ($apply) {
    Write-Host 'Mode: apply summary and description only.'
    python3 $sync --apply
} else {
    Write-Host 'Mode: read-only dry run.'
    python3 $sync
}
if ($LASTEXITCODE -ne 0) { throw "Modrinth copy sync exited $LASTEXITCODE." }

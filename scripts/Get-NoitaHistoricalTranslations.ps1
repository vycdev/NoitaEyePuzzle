<#
Prepare one exact October15,2020 localization-file request.
Default dry run does not invoke DepotDownloader or start authentication.
-Download requires the owner's authorization; -Qr uses Steam mobile login.
Never paste account credentials into chat or retain raw authentication output.
#>
[CmdletBinding()]
param([switch]$Download, [switch]$Qr, [ValidateRange(1, 3)][int]$Attempt = 1)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$taskRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$taskEvidence = Join-Path $taskRoot 'results\historical_runtime_translations_20261016'
$taskGenerated = Join-Path $taskEvidence 'generated'
$taskToolEvidence = Join-Path $taskRoot 'results\historical_payload_access_v1'
$taskToolRoot = Join-Path $taskToolEvidence 'generated\tool'
$taskTool = Join-Path $taskToolRoot 'DepotDownloader.dll'
$taskProvenancePath = Join-Path $taskToolEvidence 'TOOL_PROVENANCE.json'
$taskFileList = Join-Path $taskEvidence 'files.txt'
$taskDestinationName = $(if ($Attempt -eq 1) { 'payload-2326595580679356504' } else { "payload-2326595580679356504-retry$Attempt" })
$taskSessionName = $(if ($Attempt -eq 1) { 'download-session' } else { "download-session-retry$Attempt" })
$taskReceiptName = $(if ($Attempt -eq 1) { 'LOCAL_DOWNLOAD_RECEIPT.json' } else { "LOCAL_DOWNLOAD_RECEIPT_RETRY$Attempt.json" })
$taskDestination = Join-Path $taskGenerated $taskDestinationName
$taskSession = Join-Path $taskGenerated $taskSessionName
$taskReceiptPath = Join-Path $taskEvidence $taskReceiptName
$taskRequestedFile = 'data/translations/common_new.csv'
$taskManifest = '2326595580679356504'
$taskExpectedBytes = 1011269
$taskExpectedSha1 = '31a0596ec4eb42c85c00b3f7b505035cea665b50'
$taskDotnet = (Get-Command dotnet -ErrorAction Stop).Source

function Assert-PlainTaskPath([string]$PathToCheck) {
    $taskAncestor = [IO.Path]::GetFullPath($PathToCheck)
    while (-not [string]::IsNullOrEmpty($taskAncestor)) {
        if (Test-Path -LiteralPath $taskAncestor) {
            if ((Get-Item -LiteralPath $taskAncestor -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw "Redirected path is not allowed: $taskAncestor"
            }
        }
        $taskAncestor = [IO.Path]::GetDirectoryName($taskAncestor)
    }
}
foreach ($taskPath in @($taskTool, $taskProvenancePath, $taskFileList,
        $taskDestination, $taskSession, $taskReceiptPath)) { Assert-PlainTaskPath $taskPath }
$taskProvenance = Get-Content -LiteralPath $taskProvenancePath -Raw | ConvertFrom-Json
foreach ($taskFile in $taskProvenance.files) {
    if ([IO.Path]::GetFileName($taskFile.name) -cne $taskFile.name) { throw 'Invalid tool filename.' }
    $taskPath = Join-Path $taskToolRoot $taskFile.name
    Assert-PlainTaskPath $taskPath
    if (-not (Test-Path -LiteralPath $taskPath -PathType Leaf)) { throw "Missing pinned tool file: $($taskFile.name)" }
    if ((Get-FileHash -LiteralPath $taskPath -Algorithm SHA256).Hash.ToLowerInvariant() -cne $taskFile.sha256) {
        throw "Pinned tool hash mismatch: $($taskFile.name)"
    }
}
$taskActualFiles = @(Get-Content -LiteralPath $taskFileList | Where-Object { $_.Trim() -ne '' })
if ($taskActualFiles.Count -ne 1 -or $taskActualFiles[0] -cne $taskRequestedFile) { throw 'Exact file selector changed.' }
foreach ($taskPath in @($taskDestination, $taskSession)) {
    if (-not ([IO.Path]::GetFullPath($taskPath)).StartsWith(
            [IO.Path]::GetFullPath($taskGenerated) + [IO.Path]::DirectorySeparatorChar,
            [StringComparison]::OrdinalIgnoreCase)) { throw 'Destination escaped the owned generated directory.' }
}
$taskPlan = [ordered]@{
    mode = $(if (-not $Download) { 'DRY_RUN_NO_DOWNLOADER_OR_AUTHENTICATION' } else { 'OWNER_AUTHORIZED_DOWNLOAD' })
    app = '881100'; depot = '881101'; manifest = $taskManifest
    attempt = $Attempt
    indexed_date_utc = '2020-10-15 16:59:04'
    requested_files = @($taskRequestedFile)
    expected_bytes = $taskExpectedBytes; expected_sha1 = $taskExpectedSha1
    manifest_limit = 'Cached manifest consistency only; no verified Valve signature.'
    destination = $taskDestination
    tool_release = 'SteamRE DepotDownloader 3.4.0, existing pinned release'
    authentication = 'Download mode requires owner approval and may use Steam mobile login; the downloader can access its per-user .NET authentication store. This wrapper never reads that store.'
    scope = 'One exact localization file; no fallback filename, game execution or automatic cipher trial.'
}
$taskPlan | ConvertTo-Json -Depth 4 | Write-Output
if (-not $Download) { return }
if (Test-Path -LiteralPath $taskReceiptPath) { throw 'Existing receipt must be preserved.' }
foreach ($taskPath in @($taskDestination, $taskSession)) {
    if (Test-Path -LiteralPath $taskPath) {
        throw 'Preserve the existing destination/session; do not restart automatically.'
    }
}
if (-not $Qr -and [Console]::IsInputRedirected) { throw 'Use an interactive console or owner-approved QR flow.' }
$taskAccount = $null
if (-not $Qr) {
    $taskAccount = Read-Host 'Steam account name (enter locally; never paste into chat)'
    if ([string]::IsNullOrWhiteSpace($taskAccount)) { throw 'Account name is required.' }
}
New-Item -ItemType Directory -Path $taskDestination, $taskSession -Force | Out-Null
$taskArgs = @($taskTool, '-app', '881100', '-depot', '881101', '-manifest', $taskManifest,
    '-dir', $taskDestination, '-filelist', $taskFileList, '-loginid', '88110084', '-max-downloads', '2', '-validate')
if ($Qr) { $taskArgs += '-qr' } else { $taskArgs += @('-username', $taskAccount) }
Push-Location -LiteralPath $taskSession
try { & $taskDotnet @taskArgs; $taskExit = $LASTEXITCODE }
finally { Pop-Location; $taskAccount = $null; $taskArgs = $null }
if ($taskExit -ne 0) { throw "Downloader exited with code $taskExit; report only the error category." }
$taskPath = Join-Path $taskDestination $taskRequestedFile
$taskFiles = @()
if (Test-Path -LiteralPath $taskPath -PathType Leaf) {
    Assert-PlainTaskPath $taskPath
    $taskFiles += [ordered]@{ path = $taskRequestedFile; bytes = (Get-Item -LiteralPath $taskPath).Length;
        sha1 = (Get-FileHash -LiteralPath $taskPath -Algorithm SHA1).Hash.ToLowerInvariant();
        sha256 = (Get-FileHash -LiteralPath $taskPath -Algorithm SHA256).Hash.ToLowerInvariant() }
}
$taskMatches = $taskFiles.Count -eq 1 -and $taskFiles[0].bytes -eq $taskExpectedBytes -and $taskFiles[0].sha1 -ceq $taskExpectedSha1
$taskReceipt = [ordered]@{
    status = $(if ($taskMatches) { 'DOWNLOADED_FILE_MATCHES_CACHED_MANIFEST_PENDING_CONTENT_AUDIT' } else { 'STOP_MISSING_OR_MANIFEST_MISMATCH' })
    app = '881100'; depot = '881101'; requested_manifest = $taskManifest
    attempt = $Attempt
    files = $taskFiles; missing_requested_files = @($(if ($taskFiles.Count -eq 0) { $taskRequestedFile }))
    cached_manifest_match = $taskMatches; expected_bytes = $taskExpectedBytes; expected_sha1 = $taskExpectedSha1
    signature_verified = $false
    game_executed = $false; automatic_cipher_trials = 0
}
Assert-PlainTaskPath $taskReceiptPath
$taskStream = [IO.File]::Open($taskReceiptPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
$taskWriter = [IO.StreamWriter]::new($taskStream, [Text.UTF8Encoding]::new($false))
try { $taskWriter.Write(($taskReceipt | ConvertTo-Json -Depth 5) + "`n") }
finally { $taskWriter.Dispose(); $taskStream.Dispose() }
Write-Output "Local receipt written: $taskReceiptPath"
if (-not $taskMatches) { throw 'Missing requested file or cached-manifest mismatch; do not analyze or retry automatically.' }

<#
Prepare or run a bounded, owner-authenticated historical Noita download.
Default mode checks the pinned tool and prints the plan. Only -Download logs in.
Use -Download -Qr for owner-approved Steam mobile login without a password.
Without -Qr, run -Download in a local console; do not send credentials to chat.
The game is never launched. This wrapper never reads Steam account stores.
DepotDownloader itself can read/write authentication state in Windows per-user
.NET isolated storage, even without -remember-password. Its working folder does
not isolate that store. The owner must approve authentication.
#>
[CmdletBinding()]
param([switch]$Download, [switch]$Qr)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$taskRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$taskEvidence = Join-Path $taskRoot 'results\historical_payload_access_v1'
$taskGenerated = Join-Path $taskEvidence 'generated'
$taskToolRoot = Join-Path $taskGenerated 'tool'
$taskTool = Join-Path $taskToolRoot 'DepotDownloader.dll'
$taskDestination = Join-Path $taskGenerated 'payload-9165522404945525395'
$taskSession = Join-Path $taskGenerated 'download-session'
$taskFileList = Join-Path $taskEvidence 'files.txt'
$taskReceiptPath = Join-Path $taskEvidence 'LOCAL_DOWNLOAD_RECEIPT.json'
$taskManifest = '9165522404945525395'
$taskDotnet = (Get-Command dotnet -ErrorAction Stop).Source

function Assert-TaskPlainPath([string]$PathToCheck) {
    $taskAncestor = [IO.Path]::GetFullPath($PathToCheck)
    while (-not [string]::IsNullOrEmpty($taskAncestor)) {
        if (Test-Path -LiteralPath $taskAncestor) {
            $taskItem = Get-Item -LiteralPath $taskAncestor -Force
            if ($taskItem.Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw "Reparse-point path component is not allowed: $taskAncestor"
            }
        }
        $taskAncestor = [IO.Path]::GetDirectoryName($taskAncestor)
    }
}
foreach ($taskPath in @($taskTool, $taskDestination, $taskSession, $taskFileList, $taskReceiptPath,
        (Join-Path $taskEvidence 'TOOL_PROVENANCE.json'))) {
    Assert-TaskPlainPath $taskPath
}
$taskProvenance = Get-Content -LiteralPath (Join-Path $taskEvidence 'TOOL_PROVENANCE.json') -Raw | ConvertFrom-Json
foreach ($taskFile in $taskProvenance.files) {
    if ([IO.Path]::GetFileName($taskFile.name) -ne $taskFile.name) {
        throw 'Unexpected tool provenance path.'
    }
    $taskPath = Join-Path $taskToolRoot $taskFile.name
    if (-not (Test-Path -LiteralPath $taskPath -PathType Leaf)) {
        throw "Pinned tool file is missing: $($taskFile.name). See TOOL_PROVENANCE.json."
    }
    if ((Get-FileHash -LiteralPath $taskPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskFile.sha256) {
        throw "Pinned tool hash mismatch: $($taskFile.name)."
    }
}
$taskExpectedFiles = @('noita.exe', 'noita_dev.exe', 'data/data.wak')
$taskActualFiles = @(Get-Content -LiteralPath $taskFileList | Where-Object { $_.Trim() -ne '' })
if (($taskActualFiles -join "`n") -cne ($taskExpectedFiles -join "`n")) {
    throw 'File allowlist changed; inspect it before any download.'
}
foreach ($taskPath in @($taskDestination, $taskSession)) {
    $taskResolved = [IO.Path]::GetFullPath($taskPath)
    if (-not $taskResolved.StartsWith([IO.Path]::GetFullPath($taskGenerated) + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Download/session destination escaped generated/.'
    }
}
$taskPlan = [ordered]@{
    mode = $(if (-not $Download) { 'dry_run_no_authentication' } elseif ($Qr) { 'owner_approved_qr_download' } else { 'owner_interactive_download' })
    app = '881100'
    depot = '881101'
    manifest = $taskManifest
    indexed_date_utc = '2020-05-20 14:29:05'
    requested_files = $taskExpectedFiles
    destination = $taskDestination
    tool_release = 'SteamRE DepotDownloader 3.4.0'
    authentication = $(if ($Qr) { 'Owner scans the terminal QR using Steam mobile and approves login. No username/password argument or remember-password flag. Downloader may still persist refresh tokens/guard data in Windows per-user .NET isolated storage.' } else { 'Owner enters account name here, then password/Steam Guard directly in downloader. No password argument or remember-password flag. Downloader may still persist refresh tokens/guard data in Windows per-user .NET isolated storage.' })
    working_directory = $taskSession
    execution = 'Download only; never launch Noita. Research wrapper does not inspect Steam account stores or downloader authentication state.'
}
$taskPlan | ConvertTo-Json -Depth 4 | Write-Output
if (-not $Download) { return }
if (-not $Qr -and [Console]::IsInputRedirected) {
    throw 'Use a local interactive PowerShell console for Steam authentication.'
}
if (Test-Path -LiteralPath $taskReceiptPath) {
    throw 'A download receipt already exists; preserve and audit it before another attempt.'
}
foreach ($taskPath in @($taskDestination, $taskSession)) {
    if ((Test-Path -LiteralPath $taskPath) -and @(Get-ChildItem -LiteralPath $taskPath -Force).Count -gt 0) {
        throw "Destination/session folder already contains files; preserve and audit it before another attempt: $taskPath"
    }
}
$taskAccount = $null
if (-not $Qr) {
    $taskAccount = Read-Host 'Steam account name (enter locally; do not paste into chat)'
    if ([string]::IsNullOrWhiteSpace($taskAccount)) { throw 'Account name is required.' }
}
New-Item -ItemType Directory -Path $taskSession, $taskDestination -Force | Out-Null
$taskArgs = @($taskTool, '-app', '881100', '-depot', '881101', '-manifest', $taskManifest,
    '-dir', $taskDestination, '-filelist', $taskFileList,
    '-loginid', '88110083', '-max-downloads', '2', '-validate')
if ($Qr) { $taskArgs += '-qr' }
else { $taskArgs += @('-username', $taskAccount) }
$taskExit = $null
Push-Location -LiteralPath $taskSession
try {
    # Direct console invocation preserves private password/Steam Guard interaction.
    # QR mode may be supervised through a PTY to display its challenge to the owner.
    # Output can contain the account name. Do not archive raw login output or QR
    # challenges in research records; remove temporary QR images after the session.
    & $taskDotnet @taskArgs
    $taskExit = $LASTEXITCODE
}
finally {
    Pop-Location
    $taskAccount = $null
    $taskArgs = $null
}
if ($taskExit -ne 0) {
    throw "Downloader exited with code $taskExit. Report the error category only, without account data."
}
$taskFiles = @()
foreach ($taskName in $taskExpectedFiles) {
    $taskPath = Join-Path $taskDestination $taskName
    if (Test-Path -LiteralPath $taskPath -PathType Leaf) {
        $taskItem = Get-Item -LiteralPath $taskPath
        $taskFiles += [ordered]@{ path = $taskName; bytes = $taskItem.Length; sha256 = (Get-FileHash -LiteralPath $taskPath -Algorithm SHA256).Hash.ToLowerInvariant() }
    }
}
$taskReceipt = [ordered]@{
    status = 'DOWNLOAD_COMMAND_FINISHED_PENDING_PAYLOAD_AUDIT'
    app = '881100'; depot = '881101'; requested_manifest = $taskManifest
    files = $taskFiles
    missing_requested_files = @($taskExpectedFiles | Where-Object { $_ -notin @($taskFiles | ForEach-Object { $_.path }) })
    scope = 'Local file hashes only. Historical build identity and Eye contents remain to be checked. No game execution.'
}
$taskJson = $taskReceipt | ConvertTo-Json -Depth 5
Assert-TaskPlainPath $taskReceiptPath
$taskStream = [IO.File]::Open($taskReceiptPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
$taskWriter = [IO.StreamWriter]::new($taskStream, [Text.UTF8Encoding]::new($false))
try { $taskWriter.Write($taskJson + "`n") }
finally { $taskWriter.Dispose(); $taskStream.Dispose() }
Write-Output "Local receipt written: $taskReceiptPath"
Write-Output 'Reply that the download finished. Do not share credentials, authentication codes, or downloader authentication state.'

# Official pinned downloads only. No model generation or historical journal writes.
param([switch]$CpuOnly)
$ErrorActionPreference = 'Stop'
$project = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$pins = Get-Content -Raw -Encoding UTF8 (Join-Path $project 'config\prototype-model.json') | ConvertFrom-Json
$modelDir = Join-Path $project 'model-assets\prototype'
$runtimeDir = Join-Path $project 'runtime-assets\prototype'
New-Item -ItemType Directory -Force -Path $modelDir,$runtimeDir | Out-Null
function Get-PinnedFile($url, $destination, $expected) {
    if (Test-Path -LiteralPath $destination) {
        if ((Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) {
            throw "Existing file differs; preserved: $destination"
        }
        Write-Host "Reusing verified $destination"
        return
    }
    $partial = $destination + '.part'
    Write-Host "Downloading $url"
    # Existing partials are resumed, never deleted. Hash verification precedes promotion.
    & curl.exe --fail --location --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 7200 --retry 0 --continue-at - --output $partial $url
    if ($LASTEXITCODE -ne 0) { throw "Download stopped; partial preserved: $partial" }
    if ((Get-FileHash -LiteralPath $partial -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) { throw "Hash mismatch; preserved $partial" }
    Move-Item -LiteralPath $partial -Destination $destination
}
Get-PinnedFile $pins.model.url (Join-Path $modelDir $pins.model.file) $pins.model.sha256
if (-not $CpuOnly) {
    Get-PinnedFile $pins.runtime.vulkan_url (Join-Path $runtimeDir $pins.runtime.vulkan_file) $pins.runtime.vulkan_sha256
}
# Reuse the historical CPU archive byte-for-byte if present; never alter its files.
$oldCpu = Join-Path $project ('runtime-assets\task001\' + $pins.runtime.cpu_file)
if (-not (Test-Path -LiteralPath $oldCpu)) {
    Get-PinnedFile $pins.runtime.cpu_url (Join-Path $runtimeDir $pins.runtime.cpu_file) $pins.runtime.cpu_sha256
}
foreach ($item in @(
    @{url=('https://huggingface.co/Qwen/Qwen3-8B-GGUF/resolve/' + $pins.model.revision + '/LICENSE'); path=(Join-Path $modelDir 'LICENSE')},
    @{url=('https://huggingface.co/Qwen/Qwen3-8B-GGUF/resolve/' + $pins.model.revision + '/README.md'); path=(Join-Path $modelDir 'README.md')}
)) {
    if (-not (Test-Path -LiteralPath $item.path)) {
        & curl.exe --fail --location --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 60 --retry 0 --output ($item.path + '.part') $item.url
        if ($LASTEXITCODE -ne 0) { throw 'Required metadata unavailable; partial retained.' }
        Move-Item -LiteralPath ($item.path + '.part') -Destination $item.path
    }
}
$receipt = @{
    model_file=$pins.model.file; model_revision=$pins.model.revision; model_sha256=$pins.model.sha256
    runtime_release=$pins.runtime.release; downloads_complete_utc=[DateTime]::UtcNow.ToString('o')
}
$receipt | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $runtimeDir ('setup-' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmss') + '.json')) -Encoding UTF8
Write-Host 'Verified assets ready. No inference sent. Launch with .\start-horingsklar.cmd.'

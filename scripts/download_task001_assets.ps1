# USER-OPERATED download only. Does not extract, execute, reserve or send inference.
# Official pinned URLs; no retries, substitutions, settings changes or TLS bypass.
$ErrorActionPreference = 'Stop'
$project = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$modelDir = Join-Path $project 'model-assets\task001'
$runtimeDir = Join-Path $project 'runtime-assets\task001'
New-Item -ItemType Directory -Force -Path $modelDir,$runtimeDir | Out-Null
$assets = @(
    @{
        Url = 'https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf'
        Path = (Join-Path $modelDir 'qwen2.5-0.5b-instruct-q4_k_m.gguf')
        Hash = '74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db'
        MaxBytes = '600000000'
    },
    @{
        Url = 'https://github.com/ggml-org/llama.cpp/releases/download/b12110/llama-b12110-bin-win-cpu-x64.zip'
        Path = (Join-Path $runtimeDir 'llama-b12110-bin-win-cpu-x64.zip')
        Hash = '98901e327c252875accaf2d1bf364e10e868843b0b63468baad1aa945cdc5da2'
        MaxBytes = '500000000'
    }
)
foreach ($asset in $assets) {
    if (Test-Path -LiteralPath $asset.Path) {
        if ((Get-FileHash -LiteralPath $asset.Path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $asset.Hash) {
            throw 'Existing asset differs; preserved without overwrite. Stop and inspect.'
        }
        $asset['FinalUrl'] = 'not_recorded_existing_verified_asset'
        continue
    }
    $partialPath = $asset.Path + '.part'
    if (Test-Path -LiteralPath $partialPath) { throw 'Partial download exists; preserved. Stop and inspect.' }
    $finalUrl = & curl.exe --fail --location --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 900 --max-filesize $asset.MaxBytes --retry 0 --write-out '%{url_effective}' --output $partialPath $asset.Url
    if ($LASTEXITCODE -ne 0) { throw "Download failed with exit $LASTEXITCODE; partial preserved. No retry." }
    if ((Get-FileHash -LiteralPath $partialPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $asset.Hash) {
        throw 'Download hash mismatch; partial preserved. Do not execute.'
    }
    Move-Item -LiteralPath $partialPath -Destination $asset.Path
    $asset['FinalUrl'] = $finalUrl
}
# Small pinned metadata/licences. The handoff pins no expected hashes for these;
# retain observed hashes and inspect them before any real runtime work.
$metadata = @(
    @{ Url='https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/LICENSE'; Path=(Join-Path $modelDir 'LICENSE') },
    @{ Url='https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/README.md'; Path=(Join-Path $modelDir 'README.md') },
    @{ Url='https://raw.githubusercontent.com/ggml-org/llama.cpp/cd959bae99ff4bed22bef2604f45241c09bbb8c8/LICENSE'; Path=(Join-Path $runtimeDir 'LICENSE') },
    @{ Url='https://raw.githubusercontent.com/ggml-org/llama.cpp/cd959bae99ff4bed22bef2604f45241c09bbb8c8/tools/server/README.md'; Path=(Join-Path $runtimeDir 'server-README.md') }
)
foreach ($item in $metadata) {
    if (Test-Path -LiteralPath $item.Path) { throw 'Metadata exists; compare manually before reuse. No overwrite.' }
    $partialPath = $item.Path + '.part'
    if (Test-Path -LiteralPath $partialPath) { throw 'Partial metadata exists; preserved.' }
    $finalUrl = & curl.exe --fail --location --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 60 --max-filesize 1000000 --retry 0 --write-out '%{url_effective}' --output $partialPath $item.Url
    if ($LASTEXITCODE -ne 0) { throw "Pinned metadata unavailable (exit $LASTEXITCODE); stop without fallback." }
    Move-Item -LiteralPath $partialPath -Destination $item.Path
    $item['FinalUrl'] = $finalUrl
}
$receipt = Join-Path $runtimeDir 'download-receipt.json'
if (Test-Path -LiteralPath $receipt) { throw 'Receipt exists; preserved.' }
$entries = foreach ($item in @($assets) + @($metadata)) {
    [pscustomobject]@{ requested_url=$item.Url; final_url=$item.FinalUrl; path=$item.Path; bytes=(Get-Item -LiteralPath $item.Path).Length; sha256=(Get-FileHash -LiteralPath $item.Path -Algorithm SHA256).Hash.ToLowerInvariant() }
}
$entries | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $receipt -Encoding UTF8
Write-Output 'Downloads checked. Stop here: runtime inspection/tokenizer integration still required; no inference authorized by this script.'

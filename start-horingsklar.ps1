param([int]$Port = 8501, [switch]$OpenBrowser, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Project virtual environment missing. Run: py -3.12 -m venv .venv; .\.venv\Scripts\python.exe -m pip install -r requirements.txt'
}
$launchArgs = @('-X','utf8','-m','horingsklar.product_web','--port', $Port)
if ($OpenBrowser -and -not $NoBrowser) { $launchArgs += '--open-browser' }
& $python @launchArgs
exit $LASTEXITCODE

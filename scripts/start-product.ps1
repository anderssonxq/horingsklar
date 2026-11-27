# Process-local bootstrap; never installs a system Python or changes PATH/policy.
$ErrorActionPreference = 'Stop'
$projectPath = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location -LiteralPath $projectPath
if ($args -contains '--help') {
    Write-Host 'start-horingsklar.cmd [--backend auto|vulkan|cpu] [--device Vulkan0] [--port 8501]'
    Write-Host '                     [--asset-cache "verified project/cache root"] [--offline] [--setup-only]'
    Write-Host 'Prerequisites: Windows x64, PowerShell 5.1+, accessible CPython 3.11-3.14 x64 with pip/venv.'
    Write-Host 'Optional HORINGSKLAR_PYTHON selects your installed python.exe. No system software is installed.'
    exit 0
}
try {
    if (-not [Environment]::Is64BitOperatingSystem) { throw 'Windows x64 is required.' }
    foreach ($entry in @{'TEMP'='tmp\temp';'TMP'='tmp\temp';'PIP_CACHE_DIR'='tmp\cache\pip';'PYTHONPYCACHEPREFIX'='tmp\cache\pycache'}.GetEnumerator()) {
        $localPath = Join-Path $projectPath $entry.Value
        New-Item -ItemType Directory -Force -Path $localPath | Out-Null
        [Environment]::SetEnvironmentVariable($entry.Key, $localPath, 'Process')
    }
    $environmentPython = Join-Path $projectPath '.venv\Scripts\python.exe'
    if (Test-Path -LiteralPath (Join-Path $projectPath '.venv')) {
        if (-not (Test-Path -LiteralPath $environmentPython)) { throw 'Existing .venv is incomplete and was preserved. Rename it manually, then run again.' }
        & $environmentPython -c "import sys,struct; assert (3,11)<=sys.version_info[:2]<(3,15) and struct.calcsize('P')==8; import venv" 2>$null
        if ($LASTEXITCODE -ne 0) { throw 'Existing .venv cannot run (possibly copied from another PC). Preserve/rename it manually and run again.' }
        Write-Host 'Reusing the existing project Python environment.'
    } else {
        $candidates = [System.Collections.Generic.List[string]]::new()
        if ($env:HORINGSKLAR_PYTHON) { $candidates.Add($env:HORINGSKLAR_PYTHON) }
        else {
            $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
            if ($launcher) {
                foreach ($version in @('-3.12','-3.13','-3.11','-3.14')) {
                    try { $found = & $launcher.Source $version -c 'import sys; print(sys.executable)' 2>$null; if ($LASTEXITCODE -eq 0) { $candidates.Add([string]$found) } } catch {}
                }
            }
            foreach ($name in @('python.exe','python3.exe')) {
                $command = Get-Command $name -ErrorAction SilentlyContinue
                if ($command) { $candidates.Add($command.Source) }
            }
            foreach ($hive in @('HKCU:\Software\Python\PythonCore','HKLM:\Software\Python\PythonCore')) {
                foreach ($version in Get-ChildItem $hive -ErrorAction SilentlyContinue) {
                    $install = Get-ItemProperty (Join-Path $version.PSPath 'InstallPath') -ErrorAction SilentlyContinue
                    if ($install.ExecutablePath) { $candidates.Add($install.ExecutablePath) }
                }
            }
        }
        $selectedPython = $null
        foreach ($candidate in $candidates | Select-Object -Unique) {
            if ($candidate -match 'codex-runtimes|\\\.codex\\|\\\.venv\\') { continue }
            try {
                & $candidate -c "import sys,struct,venv,ensurepip; assert sys.implementation.name=='cpython' and (3,11)<=sys.version_info[:2]<(3,15) and struct.calcsize('P')==8; print('Using Python '+sys.version.split()[0])" 2>$null
                if ($LASTEXITCODE -eq 0) { $selectedPython=$candidate; break }
            } catch {}
        }
        if (-not $selectedPython) { throw 'No accessible CPython 3.11-3.14 x64 with venv/ensurepip was found. Install Python from python.org (pip + venv), then reopen CMD; or set HORINGSKLAR_PYTHON to that python.exe. Store aliases/denied executables are not a usable installation. Codex is not required.' }
        & $selectedPython -m venv (Join-Path $projectPath '.venv')
        if ($LASTEXITCODE -ne 0) { throw 'Could not create project .venv. Check Python venv support, permissions and free disk; partial environment preserved.' }
    }
    & $environmentPython -X utf8 (Join-Path $PSScriptRoot 'start_product.py') @args
    exit $LASTEXITCODE
} catch {
    Write-Host ('SETUP ERROR: ' + $_.Exception.Message) -ForegroundColor Red
    exit 1
}

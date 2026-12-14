# Back up the journal in the current desktop and close Reckonsolve first.
# Install this checkout without opening a journal or changing Git state.
$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot

Push-Location -LiteralPath $projectRoot
try {
    $bin = uv tool dir --bin
    if ($LASTEXITCODE -ne 0) {
        throw "Could not locate the uv tool directory."
    }
    $launchers = @("reckonsolve", "reckonsolve-cli", "rsc", "reckonsolve-dev", "reckonsolve-cli-dev", "rscd")
    $running = Get-Process | Where-Object {
        $_.ProcessName -in $launchers -and $_.Path -and (Split-Path -Parent $_.Path) -eq $bin
    }
    if ($running) {
        throw "Close the installed Reckonsolve desktop and CLI before updating."
    }

    uv sync --locked
    if ($LASTEXITCODE -ne 0) {
        throw "uv sync failed. The installed app has not been changed."
    }

    $constraints = "build\adoption\runtime-constraints.txt"
    New-Item -ItemType Directory -Path (Split-Path -Parent $constraints) -Force | Out-Null
    uv export --locked --no-dev --no-emit-project --output-file $constraints --quiet
    if ($LASTEXITCODE -ne 0) {
        throw "uv export failed. The installed app has not been changed."
    }

    # Source edits can leave the package version and project metadata unchanged.
    uv tool install --force --reinstall-package reckonsolve --python .venv\Scripts\python.exe --constraints $constraints .
    if ($LASTEXITCODE -ne 0) {
        throw "uv tool install failed. Check the error above before launching Reckonsolve."
    }

    Write-Host "Updated the Reckonsolve desktop and CLI in $bin."
    Write-Host "Run 'reckonsolve' to open the desktop first."
}
finally {
    Pop-Location
}

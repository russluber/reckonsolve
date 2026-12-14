"""Exercise the PowerShell update sequence without access to the real uv tool."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "tools/update_reckonsolve.ps1"


@pytest.mark.skipif(os.name != "nt", reason="Windows PowerShell helper")
@pytest.mark.parametrize("failure", ["sync", "export", "install", ""])
def test_update_stops_at_first_failure_and_uses_checkout(tmp_path, failure):
    checkout = tmp_path / "source checkout"
    script = checkout / "tools" / SCRIPT.name
    script.parent.mkdir(parents=True)
    shutil.copyfile(SCRIPT, script)
    # Only the stub is on PATH. Log relative to the script's working directory.
    (tmp_path / "uv.cmd").write_text(
        "@echo off\n"
        "echo %*>>calls.txt\n"
        'if "%2"=="dir" echo mock-bin\n'
        'if "%1"=="%FAIL_STEP%" exit /b 1\n'
        'if "%2"=="%FAIL_STEP%" exit /b 1\n'
        "exit /b 0\n",
        encoding="ascii",
    )
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-File", str(script)],
        cwd=tmp_path,
        env={**os.environ, "PATH": str(tmp_path), "FAIL_STEP": failure},
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    calls = (checkout / "calls.txt").read_text().splitlines()
    assert calls[:2] == ["tool dir --bin", "sync --locked"]
    assert len(calls) == {"sync": 2, "export": 3, "install": 4, "": 4}[failure]
    if len(calls) >= 3:
        assert calls[2].startswith("export --locked --no-dev --no-emit-project ")
    if len(calls) == 4:
        assert calls[3].startswith(
            "tool install --force --reinstall-package reckonsolve "
        )
        assert calls[3].endswith(
            r"--constraints build\adoption\runtime-constraints.txt ."
        )
    assert (result.returncode == 0) == (not failure), result.stderr
    assert ("Updated the Reckonsolve" in result.stdout) == (not failure)

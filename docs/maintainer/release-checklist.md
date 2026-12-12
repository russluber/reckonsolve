# Source release checklist

Use this repeatable process for a source release. Completed acceptance and dated test results belong in [the archive](../archive/README.md), not in the next release's checklist. Published v0.9.0 uses schema 21/CSV 6 and the same four supported contracts; v0.8.0 remains the historical schema-20/CSV-5 baseline. The [v0.9.0 release record](../archive/releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27) identifies its publication and evidence. For a future candidate, identify the source checkpoint and artifact as well as version. Keep its changelog entry Unreleased until publication is verified. Version metadata alone creates no release, tag or publication approval.

## Verify the candidate

1. Confirm the package version, changelog entry, intended branch/commit, and Git status.
2. From the repository root, run:

   ```powershell
   uv sync --locked
   uv run pytest
   uv run ruff check .
   uv run ruff format --check .
   git diff --check
   uv run python tools/check_docs.py
   uv run python tools/check_privacy.py tree HEAD
   uv run python tools/evaluate_search.py --size 2000
   powershell -ExecutionPolicy Bypass -File .\tools\build_windows.ps1
   ```

3. Check `uv run rscd --version` and affected command help.
4. Complete a focused human Windows checklist for the changed workflows, including both types/modes where affected. Use [disposable visual profiles](development.md#disposable-visual-review) to check palettes, scaling, widths, toolbar actions, keyboard navigation, and wrapping. Do not use stable personal data for fixtures.
5. Verify supported upgrades, refusal before mutation, search repair, separate analytics, backup/reopen, and complete CSV/dictionary output. Confirm generated artifacts remain ignored.
6. Record actual results and their limits, including whether full-suite/private-build results precede final edits. Update current guides/spec/architecture only where behavior changed. Do not reuse old acceptance as evidence for new code.

## Check repository data exposure

Follow the [privacy workflow](development.md#privacy-workflow) from the first
development checkpoint. Verify local hooks are active and the automated check is
passing for the exact staged/committed artifacts, outgoing history and public
author identity. Keep the separate human review of synthetic-data provenance.

Review the complete committed and staged file inventory before publishing. Include
text contents of JSON, INI and lock files alongside database, backup, export, log,
environment and build artifacts. Search for credentials and real machine/user
paths; inspect matches rather than treating a clean extension list as sufficient.
Synthetic fixture paths, dependency hashes and required license notices remain
legitimate source material.

Local journal ownership/location/move records, access locks, presentation settings,
moved-database notices and unfinished transfer files belong outside source tracking.
The repository ignore rules cover their filenames. Ignore rules do not remove
already tracked files; the user must remove those from tracking while preserving
the local copies needed by the app. Inspect the resulting source archive too.

Keep detailed audit output under ignored `build/<task>/` or in private notes.
Record concise dated findings and their scope in the existing release record.
Removing a file from a later commit does not erase older commits or release tags;
history/tag changes need separate authorization and coordinated user-owned steps.

## Publish the source release

1. The user adds the intended changes, commits, and pushes unless publishing is explicitly delegated.
2. On GitHub, open Releases, draft a release, and create `vX.Y.Z` from the intended release commit on the default branch.
3. Use `Reckonsolve vX.Y.Z` as the title and the matching [changelog](../../CHANGELOG.md) entry as the notes. Keep the changelog release date aligned with publication (UTC).
4. Select latest when appropriate; do not mark a stable source release as prerelease.
5. Publish and verify the tag/source archives point to the intended commit. Do not upload ignored private frozen builds. GitHub supplies the source ZIP/tarball.
6. Update any remaining candidate wording after publication. There is no separate maintained release-note draft in the active docs.

## Refresh the installed tool

Follow the user guide's [controlled update and recovery procedure](../guides/user-guide.md#adopt-the-redesigned-source). From the approved clean checkout, use the lockfile's runtime constraints and matching Python environment:

```powershell
uv sync --locked
uv export --locked --no-dev --no-emit-project --output-file build/adoption/runtime-constraints.txt
uv tool install --force --python .venv/Scripts/python.exe --constraints build/adoption/runtime-constraints.txt .
rsc --version
```

Reopen the shell if needed. This refreshes GUI/CLI scripts and their development counterparts without opening either database. The first subsequent desktop open can perform a supported recovery-backed upgrade and retirement review; version output alone does not confirm adoption. Installed-tool replacement and personal-data operations require their own authorization.

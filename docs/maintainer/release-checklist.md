# Source release checklist

Identify the exact commit, package version and artifact under review. Keep the
change summary under **Unreleased** until publication is verified. Record dated
results and limitations in the [release archive](../archive/README.md).

## Verify the candidate

1. Check that the checkout is at the intended commit and that version metadata,
   intended changes and the changelog agree. Install the locked dependencies and
   run the full [quality and documentation checks](development.md#quality-checks).
2. Run `uv run rscd --version` and the affected command help. Use the
   [search evaluation](search-evaluation.md#large-synthetic-corpus) and verify
   source and private frozen delivery with their respective
   [development procedures](development.md#source-package-readiness-checks).
3. On disposable data check supported upgrade and refusal before mutation, search
   repair, separate analytics populations, complete backup/reopen and the
   analytical CSV dictionary and provenance. Exercise native journal relocation
   and recovery when relevant. Follow the
   [acceptance criteria](../product-spec.md#38-acceptance-criteria).
4. Review affected desktop workflows with the
   [disposable visual profiles](development.md#disposable-visual-review). Check
   both types and modes where affected, Windows scaling, widths, palette, toolbar,
   keyboard and wrapping. Record the human walkthrough separately from offscreen
   results.
5. Record the version, source commit, evaluated artifact, relevant test results
   and limits. Identify any edits after earlier checks. Keep guides and the
   governing contract aligned with the behavior being published.

## Check repository data exposure

Follow the [privacy workflow](development.md#privacy-workflow) throughout
preparation. Confirm local hooks and the reviewed public author identity.
Check the complete release tree from a checkout at its intended commit.

```powershell
uv run python tools/check_privacy.py tree HEAD
```

Check the complete staged tree before committing and outgoing history before
publishing. Review paths, text and provenance in the candidate and source
package, including metadata files, package resources and license notices.
Keep real paths, journal ownership/location records, leases, preferences,
credentials and generated databases, backups, exports, environments and logs
out of the published tree. A clean filename inventory alone is insufficient.
If a path was already tracked, ignore rules do not remove that tracked copy.
Preserve the local file when arranging removal from source. Prior Git commits
and tags retain their content and need separate authorization to change.

Keep detailed findings in ignored build output or private notes. The public
release record can retain a concise redacted finding and its scope.

## Publish the source release

1. Stage and commit the reviewed changes, then push the intended branch. These
   Git and publication steps are user-owned unless explicitly delegated.
2. In GitHub Releases, draft **Reckonsolve vX.Y.Z** using the `vX.Y.Z` tag at the
   intended default-branch commit. Use the matching [changelog](../../CHANGELOG.md)
   text as the release notes.
3. Select the intended latest/stable or prerelease status and publish. GitHub
   generates the source ZIP and tarball. Keep ignored private bundles out of
   release assets.
4. Verify the published tag resolves to the intended commit and inspect the
   generated source archive. Update the changelog with the verified UTC
   publication date and resolve stale candidate wording. Retain the dated
   acceptance and verification evidence in the archive.

## Refresh the installed tool

Use the [controlled update and recovery procedure](../guides/user-guide.md#adopt-the-redesigned-source).
It covers verified pre-upgrade backup, locked runtime dependencies, matching
GUI/CLI versions and the first desktop start with any required upgrade review.
Installation and personal-data operations are separate from source publication.

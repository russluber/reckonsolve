# Reckonsolve v0.9.0 release verification

This record consolidates v0.9.0 verification, human acceptance, publication and
the subsequent repository data audit. Results apply to the source, artifact and
environment recorded for each checkpoint. The
[original readiness record](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-13-redesign-readiness.md)
retains the detailed candidate and recovery evidence. The
[product specification](../../product-spec.md) governs current behavior.

## Redesign checkpoints

| Checkpoint | Evaluated scope and evidence |
| --- | --- |
| Journal and reviewed upgrade, November 11 | At `671d50c`, the user accepted the Journal, search, retrieval, return and creation walkthrough. The 1,096-test run included disposable SQLite rollback/WAL, already-open older writers, recovery and four-contract preservation. The 2,000-Prediction mixed corpus retained complete counts and bounded rows. Automatic search missed the local latency budget, leading to explicit Enter/Search submission. [Original checkpoint](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-11-journal-workspace-review.md). |
| New Prediction and Detail, November 12 | The user accepted the requested creation, history and terminal reading checks and the responsiveness recheck at `166686c`. The earlier final source run passed 1,154 tests. Local offscreen probes on the 28-record fixture observed 40.5–117.0 ms for the longest UI heartbeat interruption and a worst steady motion-frame gap of 28.4 ms. [Original Detail record](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-11-prediction-detail-verification.md#reported-detail-completion-acceptance--2026-11-12). |
| Performance and Settings, November 12 | At `336abb5`, the user accepted report reading, report scope/returns and ordinary Settings tools. The 1,169-test run covered separate observation populations, checked read snapshots, failed tag/unit reads and isolated section versus global refusal. Offscreen initial reports took 104 ms for 48 answered records and 167 ms for 401 total records in one sample. [Original Performance record](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-12-performance-settings-verification.md). |
| Journal relocation, November 12 | At `961d202`, the user accepted the requested walkthrough. Native tests exercised exclusive authority, older writable handles, complete recovery with committed WAL and process interruption. The 1,208-test source run and the physical-device limits are retained in the [relocation verification](2026-11-12-journal-relocation-verification.md). |
| Integrated workspace, November 13 | The integration pass repaired keyboard focus after result refresh and Numeric label reflow after typography changes. The final integration run passed 1,218 tests. At `fe6a3df` the user reported the combined journeys worked and requested focused refinements. [Original integration record](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-13-final-integration-verification.md). |

Later refinements kept one canonical Timeline and exact historical targets while
improving refresh, layout and navigation. A November 20 Detail save probe on
disposable long histories measured the first Journal save's longest event-loop gap
fall from 1,699 to 101 ms in Binary and 2,319 to 122 ms in Numeric after reusing
unchanged layout items. Those local offscreen observations isolate redraw work
from save-handler timing. They are neither a cross-machine guarantee nor a native
accessibility result. The
[original refinement evidence](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-13-workspace-refinement-verification.md)
records the tested source and follow-up limits.

## Final candidate review — 2026-11-26

The complete source suite passed **1,431 tests**, with zero failures, errors or
skips, in three completed groups. An unfinished combined Qt run was excluded.
The rendering audit covered 760 observations across all 14 Detail
mode/type/lifecycle combinations, both appearances, 1×, 1.5× and 2× simulated Qt
scales, and an enlarged-font probe. The disposable SQLite snapshots matched before
and after opening panels and editors. The audit supplied offscreen evidence.

Final source distribution and wheel contents matched all 174 application files.
The wheel and source checks used Python 3.13.5, PySide6/Qt 6.11.1 and SQLite
3.47.1. The isolated wheel smoke and private Windows bundle smoke passed on
disposable data. Coverage included all four contracts, supported upgrade and
refusal, correction replay, search repair, complete backup/reopen, CSV format 6,
restart and database-free CLI help/version. The frozen delivery work also
verified the earlier build-script repair for Windows system DLL discovery.

| Evaluated candidate artifact | SHA-256 |
| --- | --- |
| 0.9.0 wheel | `28bcdd0678dc05c6ec2bc0e142a8dd05d8ab1d28b0bfed06b8ceeef9a7abdec0` |
| 0.9.0 source distribution | `8a1171a2f5a0b875b8f7a02ba50ddf0d2e937078c843bd14a199bdcaf2b3ba1b` |

The 2,000-record synthetic Adaptive Binary search run passed expected rank and
count checks. Five warm repetitions gave medians of 32.047 ms for a unique
match, 153.966 ms for 2,000 broad matches, 37.002 ms for the 80-result tag cohort
and 53.069 ms for no results. These timings describe application retrieval
during the suite run. They do not measure mixed Journal rendering latency.

An [earlier recovery rehearsal](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-13-redesign-readiness.md#recovery-with-the-previous-compatible-build)
verified a disposable schema-20 four-contract journal upgraded to schema 21
after review of two Saved Views. The protected copy reopened in the previous
compatible build with its original facts. That build refused the upgraded file
without changing it. Code reinstallation alone does not downgrade a journal.
This old-build rehearsal retains its earlier scope. The final candidate checks
used disposable installations and did not replace a personal installation.
Full details are in the
[original candidate evidence](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-13-redesign-readiness.md#final-candidate-review--2026-11-26).

### Final visual approval — 2026-11-27

The user completed the final integrated walkthrough and approved v0.9.0. The
handoff covered the four Detail contracts, draft consultation and the principal
workspaces. Keyboard returns were covered in the earlier integrated checkpoint.
The actual Windows scaling percentage was not recorded. The approval and
separate Qt probes do not establish a complete screen-reader, device, scaling or
power-loss matrix.

## Source publication — 2026-11-27

The [v0.9.0 source release](https://github.com/russluber/reckonsolve/releases/tag/v0.9.0)
was published on **2026-11-27 at 08:45:43 UTC**. The tag resolves to
[`8d1b662`](https://github.com/russluber/reckonsolve/commit/8d1b66299a78cc1b814b0a30496258b53ffe0bb6).
GitHub supplies the tagged source archives. No private bundle was uploaded.
The tag identifies the published source. The checksums above identify the
evaluated candidate packages. See the [data audit below](#committed-file-data-audit--2026-11-28)
for the correction to the original publication inventory.

## Committed-file data audit — 2026-11-28

A review of all 363 committed files at `828d8b2` found a development journal
ownership marker, `reckonsolve-journal.json`, in that tree and in the v0.9.0
tag. The marker contained a local temporary path and journal/move identifiers.
The finding involved runtime metadata. The file held no forecast text or
credentials. The audit did not identify committed journal databases, backup
exports, private notes or credential signatures in that snapshot. Its scope
was the audited tree.

Commit `d31cad9` removed the marker from tracking on `main` and expanded ignore
coverage for local journal artifacts. The published tag and earlier affected
commits retain the marker. See the
[original audit and cleanup evidence](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-13-redesign-readiness.md#committed-file-data-audit--2026-11-28)
and the current [privacy workflow](../../maintainer/development.md#privacy-workflow).

On November 28 the repository added local staged-tree, message, identity and
outgoing-history checks and a secondary GitHub Privacy workflow. November 29
repairs covered detached branch checkouts and deletion of Git references while
preserving source-bearing checks and tag annotation checks. The final focused
privacy run for those repairs passed 68 cases, including disposable workflow
and historical-ancestor regressions. GitHub confirmed success on the
[detached-checkout repair](https://github.com/russluber/reckonsolve/actions/runs/46292443119)
and the
[reference-deletion repair](https://github.com/russluber/reckonsolve/actions/runs/46293668381).
A [later run at `f67050a`](https://github.com/russluber/reckonsolve/actions/runs/48957639668)
and its local committed-tree scan also passed. These checks validate their
tested snapshots and outgoing boundaries. They leave the known historical
exposure as a separate issue.

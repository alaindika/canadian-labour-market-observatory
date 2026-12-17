# Runbook: monthly source refresh and handover

## Access and cost

All inputs are public, credential-free official downloads. No tokens, service accounts, cloud billing or paid inference. SQLite is local. Never add passwords or API keys to this project.

## Refresh policy

Refresh after a new monthly Job Bank resource appears; use the LFS reference month independently. Do not assume matching publication dates. No unattended schedule is enabled in this deliverable. A monthly release check can invoke the same CLI after the owner reviews the source availability and window.

1. Preserve the current portable archive and `data/source_manifest.json` as the prior release.
2. Activate the environment; run `python -m observatory.cli refresh --months 3`.
3. Review `reports/build_summary.json`, `reports/postings_changes.csv` and `reports/lfs_changes.csv`. The rolling window can add/remove months; those are not verified job openings/closures.
4. Inspect coverage by month, source and edition; investigate sudden external-source shifts, repeated signatures, unexpected NOC changes and missing fields.
5. Run `python -m pytest -q`. Run HTML/PDF exports and visually check charts/briefs. Re-read the narrative findings when dates change.
6. Record the source and processed hashes, test result, software versions and limitations in a new verification receipt.
7. Publish only reviewed code/derived data and correct attribution. No raw personal research datasets belong here.

`fetch` downloads missing files, reusing existing source bytes. `refresh` downloads new bytes. `build` verifies every raw source checksum against the manifest before processing. It rebuilds SQLite through a temporary database and atomic replacement. Repeated builds should produce identical CSV hashes and zero changes. Preserve the old release before a refresh, because raw working filenames represent the current release.

## Failure handling

- HTTP failure: stop; inspect the official catalogue/resource. No empty fallback, synthetic replacement or private mirror. A one-off retry after service recovery is reasonable.
- Schema change: validation stops. Compare headers and document a reviewed parser update. Do not turn off checks to force an output.
- Missing requirements text: this release deliberately has no employer-skills extractor. Do not reinterpret the occupational ratings as measured employer requirements.
- Missing French concept: preserve missingness and flag it; no inferred crosswalk. Skill-search inputs require official translations.
- Duplicate snapshot ID within a source file: stop. Repeated content signatures with different IDs are retained as audit flags.
- Unexpected record spike: inspect source mix, scope and signature concentration before discussing market changes.
- LFS dimension change: stop if filters return zero rows, schema differs or selected series are ambiguous. Never mix seasonally adjusted and unadjusted data.
- Failed tests: do not use the new release in an application until the failure is explained and fixed.

## Deployment and portability

The source package includes processed CSVs, SQLite, receipts and reports. Raw downloads and the Python environment are excluded. Roughly 400 MB of source downloads plus working space are required for a full rebuild. Offline viewing requires only the standalone HTML. Offline dashboard/tests require Python dependencies already installed.

GitHub Actions is configured for push/PR/manual testing but has not run remotely. No public repository or hosted app was created. A scheduled refresh, BigQuery loading and authenticated cloud access are outside this release.

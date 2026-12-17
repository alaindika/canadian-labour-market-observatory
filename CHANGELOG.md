# Release 0.2.0

- Standardized the project folder/package name to `canadian-labour-market-observatory`; the display name remains Canadian Labour Market Evidence Observatory.
- Added reproducible monthly signature counts and title-level geographic replication tables, with a JSON summary and a dashboard comparison chart.
- Independently verified English raw-source counts/signatures against processed results and SQL; retained resource hashes in the verification receipt.
- Updated both one-page briefs and README: November/October raw records are 10.3x, signature count rises 4.5%, and ten titles contribute 90.0% of November external records (88.7% of all selected November records). These do not identify unique vacancies or a single advertiser/feed.
- Retained the explicit signature definition and source limitations. No twelvefold vacancy-counting error or fraud claim.
- Replaced attribution with a factual AI-assistance statement; no author-completed personal review or independent human annotation is asserted.
- Extended refresh comparisons to every normalized source attribute and corrected missing/populated-value comparisons.
- Corrected zero-similarity retrieval: zero-score ties no longer earn a rank or reciprocal-rank credit. Both lexical baselines and all error cases remain published.
- Made monthly activity charts categorical to prevent automatic date ticks from mislabelling month bars.
- Added eleven tests, bringing the local suite to 41. Remote CI and Windows execution remain unverified.

# Release 0.1.0

Initial official-source pipeline, bilingual references, LFS context, lexical diagnostics, offline HTML/Streamlit dashboard, source receipts and 30 local tests.

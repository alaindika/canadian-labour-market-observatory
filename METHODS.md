# Methods and analytical limits (English)

## Evidence model

Three distinct measurement levels are kept separate: Job Bank location-snapshot records, OaSIS occupational skill profiles, and LFS general labour-market estimates. They answer different questions. A skills rating is not a hiring requirement, a title is not a full job description, and a provincial unemployment rate is not a digital-occupation demand measure.

## Ingestion and integrity

Resource discovery uses CKAN catalogue metadata and Statistics Canada's WDS. Each input has an exact URL, resource/table identifier, bytes and SHA256. Parsing is explicit about UTF-16/tab Job Bank files and UTF-8/semicolon OaSIS files. Snapshot keys are unique. Missing fields remain null. A schema mismatch fails before downstream output. SQLite replacement is atomic; current revision reports are replaced even when empty.

## Source coverage

Counts use the English edition only. French is a localized edition, not additional jobs or a measure of French-language advertising. External/direct source and advertised-language missingness are reported. Repetition fingerprints combine original title, NOC, province, first posting date and advertised pay fields. Repetition identifies review candidates; records are not automatically deleted.

## Bilingual classification

Taxonomy language editions join on exact concept IDs. Occupational ratings link to official bilingual labels by profile code; NOC hierarchy uses the explicit five-digit parent. No title-based inference supplies an official crosswalk. Unmatched source concepts remain unmatched. All displayed ratings are source values.

## Diagnostic evaluations

1. Title-to-NOC: the latest English Job Bank subset is deduplicated on original-title/provided-NOC pairs only for sampling. Sample up to 20 per NOC with seed 42. Two label-only TF-IDF approaches (word 1-2 grams; character-within-word 3-5 grams) retrieve the official OaSIS profile labels. Multiple profiles collapse to the maximum score per parent NOC for this diagnostic only. Compare with publisher NOC coding; report per-NOC agreement/coverage and macro agreement. These are silver references. An empty/OOV query has no evidence and abstains. No claim of expert-verified classification accuracy.
2. Definition-to-concept: use 33 official skill descriptions per language as queries against bilingual labels only. Definitions are excluded from the candidate index. Report Hit@1, Hit@3 and MRR for both settings, retaining every case. These official definition/code pairs are not a human-labelled employer-text test. One reference concept can omit semantically valid alternatives. Similarity thresholds are fixed heuristics, not calibrated confidence.

No train/test generalization, human annotation, LLM selection, embedding retrieval or causal effect is claimed. Both baselines are retained; no best-model claim is justified by these diagnostics alone.

## LFS interpretation

Fix geography, age, total gender, statistic and adjustment. Preserve published units and status. Use percentage-point rate changes, not percentage changes. Contextual Ontario/Canada comparisons are descriptive; the pipeline does not estimate survey variance or assert significance. No join fabricates occupation-level employment from provincial totals.

## Authorship and review

Developed with AI coding assistance (OpenAI Codex). Automated checks and analytical choices are documented. Official-source reference labels are not independent human annotations. No expert adjudication is claimed.

## Geographic replication audit

`replication.py` counts records and distinct signatures independently of the stored fingerprint. The exact signature fields are original title, NOC, province, first posting date, salary period and minimum/maximum salary. City is intentionally omitted. Consequently, the signature can collapse legitimate independent openings and is not a unique-job identifier. Counts and ratios are descriptive operational measures.

Title-level external-source groups report city-label/province counts, date sets, NOC sets and pay values. Those fields do not identify an advertiser, feed, or stable ad. Ten matching replication patterns are evidence of observed source concentration, not proof of a single origin or invalid vacancies. November/October is 10.3x; November/September is 12.1x. Percentages specify whether the denominator is all November records or only external November records.

`scripts/check_replication_source.py` reads the original English UTF-16 source bytes without the production normalizer/fingerprint function and checks monthly group counts against processed results. An independent SQLite GROUP BY reproduces the signature counts and top-ten title/location counts. The hash-linked results are in `reports/raw_replication_verification.json`.

Zero-similarity candidates are excluded from retrieval rankings. Missing reference ranks contribute zero to MRR; tied zero-evidence labels never earn credit. These are diagnostic lexical baselines, not held-out semantic performance estimates.

## Edition-specific signatures and pay

The signature uses `original_title` as supplied in each edition, not a language-independent concept identifier. September contains 890 records in each edition, but 837 distinct defined signatures in English and 853 in French. October is 818 versus 819; November is 855 in both. Title strings differ between editions; there is no validated cross-language ad key. These signature counts must be reported by edition, never treated as invariant or added together.

The ten high-replication November external titles do not share a single rate: nine have a fixed advertised rate of $50/hour, while the e-commerce title has $25/hour. A fixed rate per title is supported; one common rate across all ten is not.

The independent recount's `uses_production_normalizer: false` means it deliberately does not call the production normalizer or fingerprint builder. It checks the raw-source rows by a separate calculation and confirms the resulting counts in SQL. It still shares the explicit occupation scope and cryptographic hash utility; it is not a wholly independent expert review.

Downloaded source URLs may serve corrected/revised bytes later. Hashes detect that divergence. Processed snapshots and SQLite are bundled for offline reproduction of the charts and diagnostics; a full replay from original raw bytes requires preserving those raw snapshots separately. `fetch` retrieves the current listed resources rather than an immutable archival copy.

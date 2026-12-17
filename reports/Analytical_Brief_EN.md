# Canadian Labour Market Evidence Observatory

Alain Dika | Independent portfolio project | Data verified 17 December 2026

## Question
What can selected Job Bank records and official occupational profiles support, and where would interpretation overreach?

## Findings

- Selected English-edition records increased from 1,050 in 2026-10 to 10,799 in 2026-11 (10.3 times). Distinct defined signatures were 837, 818 and 855 across September-November; November was 4.5% above October.

- Ten external-source titles each appear 958 times: 9,580 records, 90.0% of November external records and 88.7% of all selected November records. Each spans 742 city labels and 13 provinces/territories. The observed geographic replication does not establish unique vacancies or advertiser identity.

- For 2026-11, the general unemployment rate was 7.2% in Ontario and 6.4% in Canada, changing -0.1 and -0.3 percentage points from the previous month. These are age-15+, total-gender, seasonally adjusted estimates, not ICT-specific measures.

## Recommendation
Do not interpret the November record increase as proportional growth in unique jobs or worker demand. Observed replication explains the concentration of records, but the source lacks employer and stable advertisement identifiers needed to infer unique vacancies or a single feed. Retain the direct-source comparison. Present the LFS series as contextual evidence only.

## Method and limits
Job Bank: September-November 2026, ten explicitly listed NOC 2021 unit groups; English edition for counts. French edition is localized reference data, never extra jobs. No employer-written requirements field exists in the inspected 65-column CSV schema. OaSIS 2025 provides official occupational skill levels, not extracted employer requirements. No artificial join connects provincial LFS totals to occupation-level employment. Signatures combine title, NOC, province, first date and advertised pay; city is excluded. Different legitimate openings can share one signature. Snapshot IDs are not unique vacancy IDs.

## Traceability
Sources, resource IDs, byte counts and SHA256 hashes are in data/source_manifest.json. Every output is reproducible from the source snapshots. No causal or statistical-significance claim is made from monthly changes. No LLM inference, cloud deployment or human-labelled gold-set result is claimed.

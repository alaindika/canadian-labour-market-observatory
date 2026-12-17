# Official sources and data contracts

## Job Bank

- Publisher: Employment and Social Development Canada.
- Catalogue: https://open.canada.ca/data/dataset/ea639e28-c0fc-48bf-b5dd-b8899bd43072
- Licence: https://open.canada.ca/en/open-government-licence-canada
- Three monthly files per edition: September, October, November 2026. Actual resources were discovered through the CKAN catalogue, not guessed file URLs.
- The downloads use UTF-16 and tab separators despite the CSV label. Both editions have 65 columns. Source code 0 is direct; 1 is external.
- No free-text requirements field is in the inspected schema. `Education LOS` and `Experience Level` are structured attributes, not substitutes for duties/skills text.
- The key is `(source_month, source_language, record_id)`. It identifies a source location snapshot; it is not a cross-language join or unique vacancy identity. The catalogue describes external-source fields as limited; missingness is audited rather than imputed.
- English source rows inspected: September 52,368; October 59,130; November 58,935. French has equal monthly totals in these snapshots, but distinct IDs.
- Occupation subset: 21211, 21220, 21221, 21222, 21223, 21230, 21231, 21232, 21233, 21234. Selection is explicit and versioned, not the complete ICT sector.
- Attribution for derived data: Contains information licensed under the Open Government Licence - Canada.

## OaSIS / SIPeC 2025 Version 1.0

- Publisher: Employment and Social Development Canada.
- Catalogue: https://open.canada.ca/data/dataset/10ce43bd-fb58-4969-806b-4bffebc87bec
- Same Open Government Licence - Canada.
- English/French taxonomy guides and skill-rating tables. Semicolon separators, UTF-8. The release title is 2025 v1.0 while some download filenames contain v1.1 or v4.0. Preserve the catalogue release name and exact filename/hash rather than infer a different semantic version.
- English descriptor table has 244 descriptors. Exact-code join yields 243 French counterparts. `J01d01` (Competition) has no exact counterpart in the retrieved French file. It is flagged and retained untranslated; no speculative alias is created.
- All 33 skill descriptors used in the ratings/search have official bilingual labels. Rating columns map to concept IDs through the English label in the same release. French occupation labels join by OaSIS code.
- NOC 2021 unit groups are the first five characters of the OaSIS code in this release. This is a documented hierarchy mapping, not a semantic crosswalk to another classification. Eleven subprofiles are preserved across ten selected unit groups.
- Ratings are ordinal occupational levels (0-5), not posting frequencies. Read the Canadian Rating Guide linked from the catalogue before interpreting rating differences.

## Labour Force Survey

- Publisher: Statistics Canada.
- Table: 14-10-0287-01, https://doi.org/10.25318/1410028701-eng
- WDS: https://www.statcan.gc.ca/en/developers/wds/user-guide
- API used: https://www150.statcan.gc.ca/t1/wds/rest/getFullTableDownloadCSV/14100287/en
- Licence: https://www.statcan.gc.ca/en/reference/licence
- Guide: https://www150.statcan.gc.ca/n1/pub/71-543-g/71-543-g2025001-eng.htm
- Select Canada and Ontario; January 2022 onward; 15 years and over; Total - Gender; Estimate; Seasonally adjusted. Nine indicators are retained, 1,062 rows through November 2026.
- Rate changes are percentage-point differences. Counts retain `Persons in thousands` and `scalar_factor=thousands`. Suppressed/missing values stay missing, never zero. Status and vector/coordinate fields are retained.
- LFS observations are survey estimates and may be revised. This prototype does not load variance/covariance estimates or test significance. Monthly differences are descriptive only.
- Attribution: Source: Statistics Canada, Table 14-10-0287-01. This product is independently prepared and is not endorsed by Statistics Canada.

Exact resource IDs, URLs, bytes and SHA256 digests are in `data/source_manifest.json`. Retrieval metadata records file modification time separately from the time its checksum was verified.

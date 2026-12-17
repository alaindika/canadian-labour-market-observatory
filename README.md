# Canadian Labour Market Evidence Observatory

An independent, bilingual portfolio project by Alain Dika. It combines actual Job Bank open data, official OaSIS occupational profiles, and Statistics Canada Labour Force Survey (LFS) context, with a reproducible pipeline and explicit evidence limits.

**Start here:** open `reports/Canadian_Labour_Market_Observatory.html` in a browser. It is self-contained and works offline. Read `reports/Analytical_Brief_EN.pdf` or `reports/Note_Analytique_FR.pdf` for the one-page interpretation.

## What actually ran

- Downloaded the September, October and November 2026 Job Bank files in English and French: 170,433 source records per edition inspected.
- Retained 12,739 records per edition in an explicit ten-NOC scope. Editions are never summed as additional jobs.
- Joined 243 of 244 English taxonomy descriptors to French by exact official code; all 33 skill descriptors align. The unmatched `J01d01` work-context descriptor remains unpaired.
- Loaded 11 OaSIS occupation subprofiles across the ten NOC groups; preserved subprofiles rather than averaging them into invented occupational ratings.
- Built 1,062 LFS observations for Canada and Ontario, January 2022-November 2026, with one fixed population and adjustment basis.
- Compared two untuned lexical retrieval baselines using official definition/concept pairs, and compared title retrieval with source-provided NOC codes on a fixed stratified diagnostic sample.
- Implemented source hashes, coverage audits, repeated-signature flags, SQLite uniqueness constraints, revision comparisons and offline UI tests.

The suite contains **41 passing tests**, also confirmed by [GitHub Actions run #1](https://github.com/alaindika/canadian-labour-market-observatory/actions/runs/50045458772) on commit `a2ad093fb619584106994df3264e37fcb1127ed2`. [Current CI runs](https://github.com/alaindika/canadian-labour-market-observatory/actions/workflows/tests.yml) show subsequent checks. `reports/verification.json` is the local, pre-publication test/build receipt; its remote-CI and publication flags describe that earlier checkpoint. No cloud resources, paid APIs, model inference or application submissions occurred.

## The important finding

Selected English records rise 890 → 1,050 → 10,799 across September-November 2026, while distinct defined signatures are 837 → 818 → 855. November is **10.3 times October**, not twelve times; signatures increase **4.5%** from October.

Ten external-source titles appear **958 times each**, spanning **742 city labels and 13 provinces/territories per title**. Their 9,580 records are **90.0% of November external records** and **88.7% of all selected November records**. Observed geographic replication is clear. The source has no employer or stable ad identifier, so the data cannot prove one advertiser/feed, fraud, unique vacancies, or a twelvefold vacancy-measurement error. Different legitimate openings can share a signature. See `reports/replication_summary.json` and the detailed title table.

Direct-source records are 163, 154 and 158. They provide an important comparison, not a complete representative measure of Canadian hiring.


## Run locally (Python 3.12 recommended)

Windows PowerShell, inside the extracted folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app/dashboard.py
```

Linux/macOS:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -e '.[test]'
.venv/bin/python -m pytest -q
.venv/bin/python -m streamlit run app/dashboard.py
```

The bundled processed snapshots support the dashboard and tests without downloading source data. Dependencies must first be installed. `requirements-lock.txt` records the tested Python dependency versions.

## Rebuild from official data

```bash
python -m observatory.cli fetch --months 3
python -m observatory.cli build
python scripts/export_report.py
```

For a new release, run `python -m observatory.cli refresh --months 3`, then exports and tests. `fetch` reuses existing bytes; `refresh` redownloads them. Original files require roughly 400 MB plus working space and are excluded from the portable archive. The source manifest retains their resource URLs, IDs, checksums and sizes. No credentials are required.

PDF export additionally requires ReportLab: `python -m pip install reportlab==4.4.10`, then `python scripts/export_briefs.py`. The delivered PDFs have already been rendered and checked.

## Scope and honest claims

- NOC 2021: 21211, 21220, 21221, 21222, 21223, 21230, 21231, 21232, 21233, 21234. This is a selected digital/data occupation scope, **not all ICT occupations or industries**. NOC classifies occupations; NAICS classifies industries. A 21-prefix filter would include other scientific occupations and is not used.
- Monthly Job Bank units are location-snapshot records, not unique job vacancies. Different-language snapshot IDs are not a validated bilingual pairing key.
- Inspected CSVs contain 65 structured columns, with **no free-text job-requirements field**. Skills are official occupation-level profiles, not extracted employer requirements. Job-title classification uses the actual original title field.
- OaSIS skill levels are ordinal 0-5 ratings. They are not frequencies, hiring preferences or salary effects. A Job Bank NOC unit group can have several OaSIS subprofiles; all are shown separately.
- LFS is general context, not a measure of digital occupation employment. No statistical-significance or causal claim is made from monthly changes.
- Published NOC codes are silver references. Definition-to-label pairs come from the same official taxonomy. Neither diagnostic is an independent, human-adjudicated benchmark.
- English/French source editions do not identify the language of the underlying employer ad. The advertised-language field is frequently missing. No claim about French-language employer demand is made.
- No ESCO/O*NET concordance, LLM extraction, embeddings, BigQuery deployment, forecasting or production agent is claimed.

## Repository map

- `src/observatory/fetch.py`: official catalogues, downloads and receipts.
- `core.py`: explicit source schemas, normalization, integrity, revision handling.
- `pipeline.py`: source verification, SQLite/data products and audits.
- `evaluation.py`: two reproducible lexical baselines and saved error cases.
- `charts.py`, `app/dashboard.py`: Plotly and Streamlit views.
- `scripts/`: HTML and bilingual PDF brief exports.
- `tests/`: analytical contracts and dashboard interactions.
- `reports/`: findings, metrics, verification and evidence.
- `RUNBOOK.md`, `METHODS.md`, `METHODES.md`, `INTERVIEW_GUIDE.md`: operational and interpretation notes.

## Attribution

Job Bank and OaSIS: Employment and Social Development Canada, Open Government Licence - Canada. LFS: Statistics Canada, Table 14-10-0287-01, https://doi.org/10.25318/1410028701-eng, Statistics Canada Open Licence. See `DATA_SOURCES.md`. No endorsement implied.

Developed with AI coding assistance (OpenAI Codex). Source provenance, automated checks, analytical choices and known limitations are documented in `METHODS.md` and `reports/verification.json`. No independent human-labelled gold set or expert adjudication is claimed.

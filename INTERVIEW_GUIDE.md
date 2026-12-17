# Explain this project in your own words

## A truthful 45-second explanation

I built a Canadian labour-market evidence prototype using official Job Bank, OaSIS and Labour Force Survey data. The most important decision was to inspect the files before choosing an NLP method. They did not contain the free-text requirements assumed in the initial plan, so I separated observed records from official occupational skill profiles. I also found a source-mix spike and repeated signatures that made a simple hiring-growth story unsafe. The project includes bilingual reference data, interactive charts, refresh checks and two modest text-retrieval diagnostics with the errors retained.

## Concepts to practise

- Labour force = employed + unemployed. Unemployment rate uses labour force as denominator; employment and participation rates use the relevant population. Unemployment can fall when people leave the labour force.
- Percentage points differ from percentage change. A rate moving from 6% to 7% rises one percentage point, not one percent.
- Seasonal adjustment removes recurring seasonal effects; it does not remove sampling uncertainty or make a causal inference valid.
- NOC classifies occupations; NAICS classifies industries. ICT workers can work in many industries. This selected NOC scope is not a complete ICT sector definition.
- Job ads, location snapshots and vacancies are different units. Shared titles do not prove duplicate jobs. Unique IDs do not prove independent vacancies.
- Taxonomy levels are ordinal occupation profiles. They are not employer demand frequencies.
- Published NOC labels are useful silver references but may be imperfect. Titles alone omit duties; poor classification agreement is evidence of that limitation.
- TF-IDF weights rare lexical features. Character n-grams can tolerate some spelling/morphology variation, but lexical overlap is not semantic understanding. Similarity is not confidence.

## Be ready to demonstrate

1. Trace a dashboard value through processed CSV to its raw-source receipt and source URL.
2. Explain why English/French records are not added together.
3. Run tests, change an LFS indicator, use a French skill profile and show an incorrect retrieval case.
4. Explain the November source concentration using direct/external counts.
5. Show a no-change rebuild and a test that detects a revised value or duplicated key.

## Claims this does not justify

Four years of industry experience; operating an institutional labour-market platform; an independently hand-labelled dataset; expertise in every NOC/NAICS system; actual employer-skills extraction; embeddings or autonomous agents; GCP deployment; causal labour-market effects.

## Next useful improvement

An independently reviewed set of full job descriptions, obtained from a source that actually exposes and permits reuse of requirements text. Establish annotation rules and a frozen holdout before evaluating an extractor. Do not turn occupational profiles into fake job requirements.

## Three details to explain accurately

- Current release: 41 local tests. An earlier archive had 40; the additional case checks categorical month labels. Use the test count from the exact archive/commit you share.
- Signatures are edition-specific: September is 837 English versus 853 French signatures on 890 records each. Source title strings can differ, and no bilingual ad-ID pairing is validated.
- Nine of the ten replicated titles advertise $50/hour; the e-commerce title advertises $25/hour. Say fixed pay per title, not a common pay rate for all ten.
- `uses_production_normalizer: false` describes deliberate verification through a separate raw-file calculation and SQL. It is not an absent processing step.

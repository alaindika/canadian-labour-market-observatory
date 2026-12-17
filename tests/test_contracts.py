from pathlib import Path
import sqlite3
import pandas as pd
import pytest
from observatory.core import JOB_COLUMNS, normalize_jobbank, rate_change, compare_snapshots, normalize_taxonomy
from observatory.evaluation import ConceptSearch

ROOT=Path(__file__).resolve().parents[1]

def frame(language='en', **changes):
    row={c:'NA' for c in JOB_COLUMNS[language]}
    rev={v:k for k,v in JOB_COLUMNS[language].items()}
    values={'record_id':'123','title':'data scientist','original_title':'Data Scientist','noc':'21211','external':'0','first_posted':'2026/11/01','salary_min':'40','salary_max':'50','salary_period':'Hour','province':'Ontario'}
    values.update(changes)
    row.update({rev[k]:v for k,v in values.items()})
    return pd.DataFrame([row])

@pytest.mark.parametrize('language',['en','fr'])
def test_bilingual_normalization_preserves_source_and_id(language):
    d=normalize_jobbank(frame(language),'2026-11',language)
    assert d.iloc[0].record_id=='123'
    assert d.iloc[0].source_language==language
    assert d.iloc[0].noc=='21211'

@pytest.mark.parametrize('column',['NAICS','Education LOS','Original Job Title'])
def test_schema_drift_fails_closed(column):
    with pytest.raises(ValueError,match='schema'):normalize_jobbank(frame().drop(columns=column),'2026-11','en')

def test_missing_values_are_not_zeros():
    d=normalize_jobbank(frame(salary_min='NA',salary_max='NA'),'2026-11','en')
    assert pd.isna(d.iloc[0].salary_min) and pd.isna(d.iloc[0].education)

def test_cross_month_contamination_rejected():
    with pytest.raises(ValueError,match='Month'):normalize_jobbank(frame(first_posted='2026/10/31'),'2026-11','en')

def test_duplicate_source_ids_rejected():
    with pytest.raises(ValueError,match='Duplicate'):normalize_jobbank(pd.concat([frame(),frame()]),'2026-11','en')

def test_missing_id_rejected():
    with pytest.raises(ValueError,match='Missing'):normalize_jobbank(frame(record_id='NA'),'2026-11','en')

def test_unknown_source_indicator_rejected():
    with pytest.raises(ValueError,match='indicator'):normalize_jobbank(frame(external='2'),'2026-11','en')

def test_bad_salary_flagged_not_silently_dropped():
    d=normalize_jobbank(frame(salary_min='90',salary_max='50'),'2026-11','en')
    assert len(d)==1 and d.iloc[0].salary_invalid

def test_repeated_titles_not_automatically_deduplicated():
    d=normalize_jobbank(pd.concat([frame(),frame(record_id='124')]),'2026-11','en')
    assert len(d)==2 and d.repeated_signature.all()

def test_scope_is_explicit_not_all_scientists():
    d=normalize_jobbank(frame(noc='21100'),'2026-11','en')
    assert not d.iloc[0].in_scope

@pytest.mark.parametrize('current,previous,result',[(6.,5.,1.),(5.,6.,-1.),(5.,5.,0.),(None,5.,None)])
def test_rate_changes_are_percentage_points(current,previous,result):
    assert rate_change(current,previous)==result

def test_revision_added_removed_and_changed():
    a=pd.DataFrame({'id':['a','b','c'],'value':[1.,2.,None]})
    b=pd.DataFrame({'id':['a','c','d'],'value':[3.,None,4.]})
    d=compare_snapshots(a,b,['id'],['value'])
    assert dict(zip(d.id,d.change_type))=={'a':'revised','b':'removed','d':'added'}

def test_repeated_refresh_no_changes():
    a=pd.DataFrame({'id':['a','b'],'value':[1.,None]})
    assert compare_snapshots(a,a,['id'],['value']).empty

def test_ambiguous_revision_keys_rejected():
    a=pd.DataFrame({'id':['a','a'],'value':[1,2]})
    with pytest.raises(ValueError):compare_snapshots(a,a,['id'],['value'])

@pytest.fixture(scope='module')
def concepts():return pd.read_csv(ROOT/'data/processed/concepts.csv')

def test_empty_query_abstains(concepts):assert ConceptSearch(concepts).search('')==[]
def test_out_of_vocabulary_query_abstains(concepts):assert ConceptSearch(concepts).search('zzzxqv999')==[]

def test_bilingual_label_retrieval(concepts):
    skills=concepts[concepts.concept_id.str.startswith('F.')]
    s=ConceptSearch(skills)
    for col in ['label_en','label_fr']:
        r=skills.iloc[0]
        assert s.search(r[col],k=1)[0]['concept_id']==r.concept_id

def test_bilingual_concept_join_is_by_code():
    en=pd.DataFrame({'Code':['x','y'],'Structure Type':['Descriptor']*2,'Name':['one','two'],'Description':['a','b']})
    fr=pd.DataFrame({'Code':['y','x'],'Type':['Descriptor']*2,'Nom':['deux','un'],'Description':['b','a']})
    d=normalize_taxonomy(en,fr).set_index('concept_id')
    assert d.loc['x','label_fr']=='un'

def test_missing_translation_fails():
    en=pd.DataFrame({'Code':['F.x'],'Structure Type':['Descriptor'],'Name':['one'],'Description':['a']})
    fr=pd.DataFrame({'Code':['y'],'Type':['Descriptor'],'Nom':['deux'],'Description':['b']})
    with pytest.raises(ValueError,match='bilingual'):normalize_taxonomy(en,fr)

def test_reference_data_has_no_invented_concepts(concepts):
    assert concepts.concept_id.is_unique
    skills=concepts[concepts.concept_id.str.startswith('F.')]
    assert skills[['label_en','label_fr']].notna().all().all()

def test_sqlite_integrity_and_language_separation():
    with sqlite3.connect(ROOT/'data/processed/observatory.sqlite') as c:
        assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert c.execute('SELECT count(*) FROM postings').fetchone()[0]>0
        assert {r[0] for r in c.execute('SELECT DISTINCT source_language FROM postings')}=={'en','fr'}
        assert not c.execute('SELECT source_month,source_language,record_id,count(*) FROM postings GROUP BY 1,2,3 HAVING count(*)>1').fetchall()

def test_lfs_is_a_single_comparable_population():
    d=pd.read_csv(ROOT/'data/processed/lfs.csv')
    assert set(d.geography)=={'Ontario','Canada'}
    assert set(d.adjustment)=={'Seasonally adjusted'}
    assert not d.duplicated(['month','geography','indicator']).any()
    assert d[d.indicator.str.endswith('rate')].unit.eq('Percent').all()

def test_published_counts_use_english_only():
    coverage=pd.read_csv(ROOT/'data/processed/coverage.csv')
    counts=pd.read_csv(ROOT/'data/processed/record_counts.csv')
    assert counts.records.sum()==coverage.loc[coverage.source_language.eq('en'),'selected_records'].sum()

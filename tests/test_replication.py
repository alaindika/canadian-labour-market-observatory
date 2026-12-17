import json
import pandas as pd
from observatory.replication import audit_replication
from observatory.core import compare_snapshots


def fixture():
    rows=[]
    for lang in ['en','fr']:
        for month,n in [('2026-10',1),('2026-11',3)]:
            for i in range(n):
                rows.append(dict(source_language=lang,source_month=month,original_title='Remote analyst',noc='21222',province='Ontario',first_posted=month+'-01',salary_period='Hour',salary_min=50.,salary_max=50.,external=1,city=['City A','City B','City C'][i],reported_vacancies=1.))
    return pd.DataFrame(rows)


def test_location_replication_preserves_records_but_not_vacancy_inference(tmp_path):
    result=audit_replication(fixture(),tmp_path)
    en=[x for x in result['monthly'] if x['source_language']=='en']
    assert [x['records'] for x in en]==[1,3]
    assert [x['distinct_signatures'] for x in en]==[1,1]
    assert result['raw_record_ratio_to_previous']==3
    assert result['signature_change_pct']==0
    assert result['latest_top10'][0]['distinct_city_labels']==3
    assert 'unique vacancy count' in result['inferences_not_supported']


def test_editions_are_never_added_as_extra_jobs(tmp_path):
    result=audit_replication(fixture(),tmp_path)
    assert result['latest_records']==3
    assert len(result['monthly'])==4


def test_signature_sensitive_to_advertised_pay(tmp_path):
    d=fixture();d.loc[(d.source_language=='en')&(d.source_month=='2026-11')&d.city.eq('City C'),'salary_min']=55.
    r=audit_replication(d,tmp_path)
    assert r['latest_signatures']==2


def test_external_share_denominator_is_external_not_monthly_change(tmp_path):
    d=fixture();extra=d.iloc[[0]].copy();extra.source_month='2026-11';extra.external=0;extra.original_title='Direct analyst';d=pd.concat([d,extra],ignore_index=True)
    r=audit_replication(d,tmp_path)
    assert r['top10_share_latest_external_pct']==100.
    assert r['top10_share_latest_all_pct']==75.


def test_missing_signature_values_remain_comparable(tmp_path):
    d=fixture();d[['salary_min','salary_max']]=pd.NA
    assert audit_replication(d,tmp_path)['latest_signatures']==1


def test_city_change_detected_when_refresh_values_include_city():
    old=pd.DataFrame({'id':['1'],'city':['A']});new=pd.DataFrame({'id':['1'],'city':['B']})
    assert compare_snapshots(old,new,['id'],['city']).iloc[0].change_type=='revised'


def test_nullable_missing_to_value_and_value_to_missing_are_revisions():
    old=pd.DataFrame({'id':['a','b','c'],'value':pd.array([None,2,None],dtype='Float64')})
    new=pd.DataFrame({'id':['a','b','c'],'value':pd.array([1,None,None],dtype='Float64')})
    changes=compare_snapshots(old,new,['id'],['value'])
    assert set(changes.id)=={'a','b'}


def test_object_missing_and_nullable_text_are_equal_until_value_changes():
    old=pd.DataFrame({'id':['a','b'],'value':[float('nan'),'same']})
    new=pd.DataFrame({'id':['a','b'],'value':[pd.NA,'same']})
    assert compare_snapshots(old,new,['id'],['value']).empty
    new.loc[0,'value']='changed'
    assert list(compare_snapshots(old,new,['id'],['value']).id)==['a']


def test_zero_similarity_never_receives_a_ranked_result():
    from observatory.evaluation import ConceptSearch
    concepts=pd.DataFrame({'concept_id':['a','b'],'label_en':['python','sql'],'label_fr':['python','sql']})
    assert ConceptSearch(concepts,'word_labels').search('zzzxqv999',k=2,min_score=0)==[]


def test_positive_result_does_not_include_zero_score_tie():
    from observatory.evaluation import ConceptSearch
    concepts=pd.DataFrame({'concept_id':['a','b'],'label_en':['python','sql'],'label_fr':['python','sql']})
    results=ConceptSearch(concepts,'word_labels').search('python',k=2,min_score=0)
    assert [r['concept_id'] for r in results]==['a']


def test_month_comparison_uses_literal_month_categories_not_auto_date_ticks():
    from observatory.charts import replication_chart
    d=pd.DataFrame({'source_language':['en']*3,'source_month':['2026-09','2026-10','2026-11'],'records':[890,1050,10799],'distinct_signatures':[837,818,855]})
    fig=replication_chart(d)
    assert fig.layout.xaxis.type=='category'
    assert list(fig.data[0].x)==['2026-09','2026-10','2026-11']
    assert list(fig.data[0].y)==[890,1050,10799]

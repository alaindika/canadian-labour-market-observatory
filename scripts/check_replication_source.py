"""Independent raw-file and SQL checks of the replication headline.
Does not reuse the production normalizer or fingerprint implementation.
"""
from pathlib import Path
import json,sqlite3
import pandas as pd
from observatory.fetch import sha256
from observatory.core import NOC_SCOPE

ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'data/source_manifest.json').read_text())
reported=pd.read_csv(ROOT/'reports/replication_monthly.csv')
fields=['Original Job Title','NOC21 Code','Province/Territory','First Posting Date','Salary Per','Salary Minimum','Salary Maximum']
checks=[]
for source in manifest['sources']:
    if source.get('kind')!='jobbank' or source.get('language')!='en':continue
    path=ROOT/source['path'];assert sha256(path)==source['sha256']
    raw=pd.read_csv(path,sep='\t',encoding='utf-16',dtype=str,keep_default_na=False,usecols=fields+['External Indicator','City'])
    raw=raw.apply(lambda c:c.str.strip());raw=raw[raw['NOC21 Code'].isin(NOC_SCOPE)]
    sig=len(raw[fields].drop_duplicates())
    r=reported[(reported.source_month==source['month'])&(reported.source_language=='en')].iloc[0]
    assert len(raw)==int(r.records) and sig==int(r.distinct_signatures)
    checks.append(dict(month=source['month'],source_sha256=source['sha256'],raw_records=len(raw),raw_distinct_signatures=sig))
with sqlite3.connect(ROOT/'data/processed/observatory.sqlite') as c:
    for item in checks:
        result=c.execute('''SELECT count(*) FROM (SELECT original_title,noc,province,first_posted,salary_period,salary_min,salary_max FROM postings WHERE source_language='en' AND source_month=? GROUP BY 1,2,3,4,5,6,7)''',(item['month'],)).fetchone()[0]
        assert result==item['raw_distinct_signatures'];item['sql_distinct_signatures']=result
    rows=c.execute('''SELECT original_title,count(*),count(DISTINCT city),count(DISTINCT province) FROM postings WHERE source_language='en' AND source_month='2026-11' AND external=1 GROUP BY original_title ORDER BY count(*) DESC, original_title LIMIT 10''').fetchall()
    assert len(rows)==10 and all(tuple(x[1:])==(958,742,13) for x in rows)
result={'status':'PASS','checks':checks,'top10_sql_verified':True,'uses_production_normalizer':False,
        'conclusion':'Geographic replication observed directly in official source bytes and independently counted in SQL; not a unique vacancy estimate.'}
(ROOT/'reports/raw_replication_verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))

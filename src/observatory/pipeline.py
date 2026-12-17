"""Build portable, source-grounded data products; preserve revision evidence."""
from pathlib import Path
import json
import pandas as pd
from .core import normalize_jobbank,audit_jobbank,normalize_taxonomy,normalize_ratings,load_lfs,write_database,compare_snapshots
from .fetch import sha256
from .replication import audit_replication
from .evaluation import run_benchmark, run_title_benchmark


def build(root):
    root=Path(root); raw=root/'data/raw';out=root/'data/processed';out.mkdir(parents=True,exist_ok=True)
    reports=root/'reports';reports.mkdir(exist_ok=True)
    manifest=json.loads((root/'data/source_manifest.json').read_text())
    frames=[];audits=[]
    for src in manifest['sources']:
        p=root/src['path']
        if sha256(p)!=src['sha256']:raise ValueError(f'Source checksum mismatch: {p.name}')
        if src.get('kind')=='jobbank':
            d=normalize_jobbank(pd.read_csv(p,encoding='utf-16',sep='\t',dtype=str,keep_default_na=False),src['month'],src['language'])
            audits.append(audit_jobbank(d));frames.append(d[d.in_scope].copy())
    postings=pd.concat(frames,ignore_index=True)
    replication=audit_replication(postings,reports)
    concepts=normalize_taxonomy(pd.read_csv(raw/'oasis-0.csv',sep=';'),pd.read_csv(raw/'oasis-1.csv',sep=';'))
    ratings=normalize_ratings(pd.read_csv(raw/'oasis-2.csv',sep=';',dtype=str),concepts)
    # French occupation labels are joined by official occupation code, never by position.
    fr=pd.read_csv(raw/'oasis-3.csv',sep=';',dtype=str)
    labels=fr.iloc[:,:2].set_axis(['oasis_code','occupation_fr'],axis=1)
    ratings=ratings.merge(labels,on='oasis_code',how='left',validate='many_to_one')
    if ratings.occupation_fr.isna().any():raise ValueError('Missing French occupation labels')
    lfs=load_lfs(raw/'lfs.zip')
    revisions=[]
    for name,d,keys,values in [('postings',postings,['source_month','source_language','record_id'],[c for c in postings if c not in ['source_month','source_language','record_id','in_scope','repetition_fingerprint','repeated_signature']]),('lfs',lfs,['month','geography','indicator'],[c for c in lfs if c not in ['month','geography','indicator']])]:
        previous=out/f'{name}.csv'
        if previous.exists():
            old=pd.read_csv(previous,dtype={**{k:str for k in keys},'noc':str})
            delta=compare_snapshots(old,d,keys,values)
            # Always replace the current comparison, including an empty result.
            # A stale non-empty report must never survive a no-change rebuild.
            delta.to_csv(reports/f'{name}_changes.csv',index=False)
            revisions.append({'dataset':name,'prior_snapshot_available':True,'changes':len(delta)})
        else:revisions.append({'dataset':name,'prior_snapshot_available':False,'changes':None})
    tables={'postings':postings,'concepts':concepts,'ratings':ratings,'lfs':lfs,'coverage':pd.DataFrame(audits)}
    for name,d in tables.items():d.to_csv(out/f'{name}.csv',index=False)
    write_database(out/'observatory.sqlite',tables)
    # Snapshot totals always use English only. French is a localized edition, not extra jobs.
    en=postings[postings.source_language.eq('en')]
    counts=en.groupby(['source_month','province','noc'],dropna=False).size().rename('records').reset_index()
    counts.to_csv(out/'record_counts.csv',index=False)
    direct=en[en.external.eq(0)]
    wages=direct[~direct.salary_invalid & direct.salary_min.notna()].groupby(['source_month','noc','salary_period']).agg(n=('salary_min','size'),median_advertised_min=('salary_min','median')).reset_index()
    wages.to_csv(out/'advertised_pay.csv',index=False)
    metrics=run_benchmark(concepts,reports)
    title_metrics=run_title_benchmark(postings,ratings,reports)
    summary={'months':manifest['months'],'selected_english_records':len(en),'selected_french_records':int(postings.source_language.eq('fr').sum()),
             'taxonomy_concepts':len(concepts),'bilingual_concepts':int(concepts.translation_available.sum()),'skill_concepts':int(concepts.concept_id.str.startswith('F.').sum()),
             'occupation_profiles':ratings.oasis_code.nunique(),'lfs_rows':len(lfs),
             'lfs_latest_month':lfs.month.max(),'coverage':audits,'refresh_comparison':revisions,
             'requirements_text_available':False,'model_inference_performed':False,'replication_audit':'reports/replication_summary.json',
             'outputs':{p.name:sha256(p) for p in out.glob('*.csv')}}
    (reports/'build_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    return summary

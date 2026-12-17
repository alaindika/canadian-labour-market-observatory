"""Descriptive location replication. No vacancy, advertiser or fraud inference."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

SIGNATURE_FIELDS = ['original_title','noc','province','first_posted','salary_period','salary_min','salary_max']


def audit_replication(postings: pd.DataFrame, output: Path):
    """Preserve records; report distinct signatures as an operational definition.

    City and advertiser are not in the signature. Separate legitimate openings can
    share it. It must never be renamed 'unique jobs' or used as a vacancy estimate.
    """
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    monthly=[];titles=[]
    for (edition,month),g in postings.groupby(['source_language','source_month'],sort=True):
        external=g[g.external.eq(1)]
        nsign=len(g[SIGNATURE_FIELDS].drop_duplicates())
        monthly.append({'source_language':edition,'source_month':month,'records':len(g),'distinct_signatures':nsign,
                        'records_per_signature':len(g)/nsign if nsign else None,
                        'external_records':len(external),'direct_records':int(g.external.eq(0).sum()),
                        'external_noc21222':int(external.noc.eq('21222').sum()),
                        'external_remote_prefix_pct':float(external.original_title.fillna('').str.startswith('Remote').mean()*100) if len(external) else None})
        for title,rows in external.groupby('original_title',dropna=False):
            titles.append({'source_language':edition,'source_month':month,'original_title':title,'records':len(rows),
                           'distinct_city_labels':int(rows.city.nunique()),'distinct_provinces_territories':int(rows.province.nunique()),
                           'first_posted_dates':json.dumps(sorted(rows.first_posted.dropna().unique().tolist())),
                           'noc_codes':json.dumps(sorted(rows.noc.dropna().unique().tolist())),
                           'reported_vacancy_values':json.dumps(sorted(rows.reported_vacancies.dropna().unique().tolist())),
                           'salary_periods':json.dumps(sorted(rows.salary_period.dropna().unique().tolist())),
                           'salary_min_values':json.dumps(sorted(rows.salary_min.dropna().unique().tolist())),
                           'salary_max_values':json.dumps(sorted(rows.salary_max.dropna().unique().tolist()))})
    monthly=pd.DataFrame(monthly);titles=pd.DataFrame(titles).sort_values(['source_language','source_month','records','original_title'],ascending=[True,True,False,True])
    monthly.to_csv(output/'replication_monthly.csv',index=False)
    titles.to_csv(output/'external_title_replication.csv',index=False)
    en=monthly[monthly.source_language.eq('en')].sort_values('source_month')
    latest=en.iloc[-1];prior=en.iloc[-2] if len(en)>1 else None
    top=titles[(titles.source_language=='en')&(titles.source_month==latest.source_month)].head(10)
    top_n=int(top.records.sum())
    result={'signature_fields':SIGNATURE_FIELDS,'definition':'distinct observed title/NOC/province/first-date/pay combinations; city omitted; not unique jobs',
            'latest_month':str(latest.source_month),'latest_records':int(latest.records),'latest_signatures':int(latest.distinct_signatures),
            'previous_month':str(prior.source_month) if prior is not None else None,
            'raw_record_ratio_to_previous':float(latest.records/prior.records) if prior is not None and prior.records else None,
            'signature_change_pct':float((latest.distinct_signatures/prior.distinct_signatures-1)*100) if prior is not None and prior.distinct_signatures else None,
            'top10_title_records':top_n,'top10_share_latest_external_pct':float(top_n/latest.external_records*100) if latest.external_records else None,
            'top10_share_latest_all_pct':float(top_n/latest.records*100) if latest.records else None,
            'latest_distinct_original_titles':int(postings[(postings.source_language=='en')&(postings.source_month==latest.source_month)].original_title.nunique()),
            'inferences_not_supported':['unique vacancy count','number or identity of advertisers/feeds','fraud','a twelvefold measurement error','causal demand change'],
            'monthly':monthly.to_dict('records'),'latest_top10':top.to_dict('records')}
    (output/'replication_summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    return result

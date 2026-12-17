"""Pure transformations and explicit analytical contracts."""
from __future__ import annotations
import hashlib, json, re, sqlite3, unicodedata, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

# Explicit portfolio scope, not a definition of all Canadian ICT employment.
NOC_SCOPE = ['21211','21220','21221','21222','21223','21230','21231','21232','21233','21234']
MISSING = {'','NA','N/A','*No data','*Aucune donnée','NaN'}
JOB_COLUMNS = {
'en': {'WIC Job Location Snapshot ID':'record_id','Job Title':'title','Original Job Title':'original_title','NOC21 Code':'noc','NOC21 Code Name':'noc_label','External Indicator':'external','First Posting Date':'first_posted','Vacancy Count':'reported_vacancies','Official Language':'advertised_language','Education LOS':'education','Experience Level':'experience','NAICS':'naics','Province/Territory':'province','City':'city','Salary Per':'salary_period','Salary Minimum':'salary_min','Salary Maximum':'salary_max'},
'fr': {'ID WIC Lieu emploi':'record_id',"Appellation d'emploi":'title','Appellation affichée sur Source':'original_title','Code CNP 2021':'noc','Code CNP21 nom':'noc_label','Indicateur Source Externe':'external',"Date initiale affichage de l'offre d'emploi":'first_posted','Nombre de postes vacants':'reported_vacancies','Langue officielle':'advertised_language',"Éducation Niveau d'études":'education',"Niveau d'expérience":'experience','SCIAN':'naics','Provinces/Territoires':'province','Ville':'city','Salaire par':'salary_period','Salaire Minimum':'salary_min','Salaire Maximum':'salary_max'}}
PROVINCES_FR = {'Québec':'Quebec','Ontario':'Ontario','Colombie-Britannique':'British Columbia','Alberta':'Alberta','Manitoba':'Manitoba','Nouveau-Brunswick':'New Brunswick','Terre-Neuve-et-Labrador':'Newfoundland and Labrador','Territoires du Nord-Ouest':'Northwest Territories','Nouvelle-Écosse':'Nova Scotia','Nunavut':'Nunavut',"Île-du-Prince-Édouard":'Prince Edward Island','Saskatchewan':'Saskatchewan','Yukon':'Yukon'}

def normalize_text(value):
    s=unicodedata.normalize('NFKD',str(value).casefold())
    return re.sub(r'\s+',' ',''.join(c for c in s if not unicodedata.combining(c))).strip()

def normalize_jobbank(frame, month, language):
    mapping=JOB_COLUMNS[language]
    missing=set(mapping)-set(frame)
    if missing: raise ValueError(f'Job Bank schema changed: {sorted(missing)}')
    d=frame[list(mapping)].rename(columns=mapping).copy()
    d=d.apply(lambda x:x.astype(str).str.strip()).replace(list(MISSING),pd.NA)
    if d.record_id.isna().any():raise ValueError('Missing record IDs')
    d['source_month']=month;d['source_language']=language
    if d.record_id.duplicated().any():raise ValueError('Duplicate source record IDs')
    dates=pd.to_datetime(d.first_posted,format='%Y/%m/%d',errors='raise')
    if not dates.dt.strftime('%Y-%m').eq(month).all():raise ValueError('Month/source mismatch')
    d['first_posted']=dates.dt.strftime('%Y-%m-%d')
    if not d.external.dropna().isin(['0','1']).all():raise ValueError('Unknown source indicator')
    d['external']=d.external.astype('Int64')
    for c in ('reported_vacancies','salary_min','salary_max'):d[c]=pd.to_numeric(d[c],errors='raise').astype('Float64')
    bad=(d.salary_min>d.salary_max).fillna(False)
    d['salary_invalid']=bad
    d['province']=d.province.replace(PROVINCES_FR)
    d['salary_period']=d.salary_period.replace({'Heure':'Hour','Année':'Year','An':'Year','Mois':'Month','Semaine':'Week','Jour':'Day'})
    d['in_scope']=d.noc.isin(NOC_SCOPE)
    # This is a suspicious repetition diagnostic, NOT a deduplication rule.
    fields=['original_title','noc','province','first_posted','salary_period','salary_min','salary_max']
    d['repetition_fingerprint']=d[fields].astype('string').fillna('<missing>').agg('|'.join,axis=1).map(lambda s:hashlib.sha256(s.encode()).hexdigest())
    d['repeated_signature']=d.repetition_fingerprint.duplicated(keep=False)
    return d

def audit_jobbank(d):
    scope=d[d.in_scope]
    return {'source_month':d.source_month.iloc[0],'source_language':d.source_language.iloc[0],
            'all_source_records':len(d),'selected_records':len(scope),'external_records':int(scope.external.eq(1).sum()),
            'direct_records':int(scope.external.eq(0).sum()),'missing_education':int(scope.education.isna().sum()),
            'missing_naics':int(scope.naics.isna().sum()),'missing_advertised_language':int(scope.advertised_language.isna().sum()),
            'repeated_signature_records':int(scope.repeated_signature.sum()),'invalid_salary_records':int(scope.salary_invalid.sum()),
            'requirements_text_available':False}

def normalize_taxonomy(en,fr):
    en=en[en['Structure Type'].eq('Descriptor')].rename(columns={'Code':'concept_id','Name':'label_en','Description':'description_en'})
    fr=fr.rename(columns={fr.columns[0]:'concept_id',fr.columns[2]:'label_fr',fr.columns[3]:'description_fr'})
    if en.concept_id.duplicated().any() or fr.concept_id.duplicated().any():raise ValueError('Duplicate concept IDs')
    out=en[['concept_id','label_en','description_en']].merge(fr[['concept_id','label_fr','description_fr']],on='concept_id',how='left',validate='one_to_one')
    out['translation_available']=out[['label_fr','description_fr']].notna().all(axis=1)
    # Preserve missing translations outside scope. Never invent a crosswalk.
    # All skill descriptors used by search/ratings must have official translations.
    if not out.loc[out.concept_id.str.startswith('F.'),'translation_available'].all():
        raise ValueError('Incomplete bilingual skills taxonomy')
    out['version']='OaSIS 2025 v1.0';return out

def normalize_ratings(ratings,taxonomy):
    lookup=taxonomy.set_index('label_en').concept_id
    missing=set(ratings.columns[2:])-set(lookup.index)
    if missing:raise ValueError(f'Unmapped rating columns: {missing}')
    base=ratings.rename(columns={ratings.columns[0]:'oasis_code',ratings.columns[1]:'occupation_en'})
    base=base[base.oasis_code.str[:5].isin(NOC_SCOPE)]
    d=base.melt(id_vars=['oasis_code','occupation_en'],var_name='label_en',value_name='rating')
    d['concept_id']=d.label_en.map(lookup);d['noc']=d.oasis_code.str[:5]
    d['rating']=pd.to_numeric(d.rating,errors='raise')
    if not d.rating.between(0,5).all():raise ValueError('Skill rating outside 0-5 range')
    return d.merge(taxonomy[['concept_id','label_fr','description_en','description_fr']],on='concept_id',validate='many_to_one')

def load_lfs(zip_path):
    selections=[]
    with zipfile.ZipFile(zip_path) as z:
        names=[n for n in z.namelist() if n.endswith('.csv') and 'MetaData' not in n]
        if len(names)!=1:raise ValueError('Unexpected LFS archive schema')
        with z.open(names[0]) as f:
            for d in pd.read_csv(f,chunksize=100000,low_memory=False):
                gender='Gender' if 'Gender' in d else 'Sex'
                required={'REF_DATE','GEO','Labour force characteristics','Data type','Age group',gender,'Statistics','VALUE','UOM','SCALAR_FACTOR','STATUS'}
                if not required<=set(d):raise ValueError(f'LFS schema changed: {required-set(d)}')
                # Source label changed across vintages; select exactly one total category.
                g=d[gender].astype(str).str.casefold().isin(['total - gender','both sexes','total, gender','total - sex'])
                mask=(d.REF_DATE.ge('2022-01') & d.GEO.isin(['Canada','Ontario']) & g & d['Age group'].eq('15 years and over') & d['Data type'].eq('Seasonally adjusted') & d['Statistics'].eq('Estimate'))
                selections.append(d.loc[mask].copy())
    out=pd.concat(selections,ignore_index=True)
    if out.empty:raise ValueError('LFS filters matched no rows; inspect source categories')
    out=out.rename(columns={'REF_DATE':'month','GEO':'geography','Labour force characteristics':'indicator','VALUE':'value','UOM':'unit','SCALAR_FACTOR':'scalar_factor','Data type':'adjustment','STATUS':'status'})
    keep=['month','geography','indicator','value','unit','scalar_factor','adjustment','status','VECTOR','COORDINATE']
    out=out[keep].sort_values(['geography','indicator','month'])
    if out.duplicated(['month','geography','indicator']).any():raise ValueError('Ambiguous LFS series')
    return out

def rate_change(current,previous):
    if pd.isna(current) or pd.isna(previous):return None
    return float(current)-float(previous)  # percentage points, NOT percent change

def compare_snapshots(old,new,keys,values):
    if old.duplicated(keys).any() or new.duplicated(keys).any():raise ValueError('Duplicate snapshot keys')
    joined=old.merge(new,on=keys,how='outer',suffixes=('_old','_new'),indicator=True)
    changed=joined['_merge'].ne('both')
    for v in values:
        a,b=joined[v+'_old'],joined[v+'_new']
        # Extension-array NA values must not enter Python's boolean coercion.
        av=a.astype(object).where(a.notna(),None)
        bv=b.astype(object).where(b.notna(),None)
        changed |= ~(av.eq(bv).fillna(False)|(a.isna()&b.isna()))
    result=joined.loc[changed].copy();result['change_type']=result['_merge'].map({'left_only':'removed','right_only':'added','both':'revised'}).astype(str)
    return result.drop(columns='_merge')

def write_database(path,tables):
    path=Path(path);temp=path.with_suffix('.tmp.sqlite')
    temp.unlink(missing_ok=True)
    try:
        with sqlite3.connect(temp) as c:
            for name,d in tables.items():d.to_sql(name,c,index=False,if_exists='fail')
            c.execute('CREATE UNIQUE INDEX job_key ON postings(source_month,source_language,record_id)')
            c.execute('CREATE UNIQUE INDEX concept_key ON concepts(concept_id)')
            c.execute('CREATE UNIQUE INDEX lfs_key ON lfs(month,geography,indicator)')
            if c.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('SQLite integrity failure')
        temp.replace(path)
    finally:temp.unlink(missing_ok=True)

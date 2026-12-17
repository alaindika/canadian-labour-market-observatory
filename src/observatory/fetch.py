"""Official source discovery and content-addressed retrieval receipts."""
from __future__ import annotations
import hashlib, json, time
from datetime import datetime, timezone
from pathlib import Path
import requests

JOBBANK = 'ea639e28-c0fc-48bf-b5dd-b8899bd43072'
OASIS = '10ce43bd-fb58-4969-806b-4bffebc87bec'
LICENCE = 'https://open.canada.ca/en/open-government-licence-canada'

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''): h.update(block)
    return h.hexdigest()

def download(url, path, refresh=False):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    if refresh or not path.exists():
        temp = path.with_suffix(path.suffix+'.part')
        try:
            with requests.get(url, stream=True, timeout=(15,120)) as r:
                r.raise_for_status()
                with temp.open('wb') as f:
                    for chunk in r.iter_content(1024*1024): f.write(chunk)
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
    return {'url':url, 'path':str(path), 'sha256':sha256(path), 'bytes':path.stat().st_size,
            'file_mtime_utc':datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
            'verified_at_utc':datetime.now(timezone.utc).isoformat()}

def catalogue(ident):
    r=requests.get('https://open.canada.ca/data/api/3/action/package_show',params={'id':ident},timeout=60)
    r.raise_for_status(); d=r.json()
    if not d.get('success'): raise ValueError('Catalogue response failed')
    return d

def fetch_sources(root, months=3, refresh=False):
    if not 1 <= months <= 12: raise ValueError('months must be between 1 and 12')
    root=Path(root); raw=root/'data/raw'; raw.mkdir(parents=True,exist_ok=True)
    receipts=[]
    for name,ident in [('jobbank',JOBBANK),('oasis',OASIS)]:
        p=raw/f'{name}-catalogue.json'
        if refresh or not p.exists(): p.write_text(json.dumps(catalogue(ident),ensure_ascii=False,indent=2))
        receipts.append({'url':f'https://open.canada.ca/data/api/3/action/package_show?id={ident}',
                         'path':str(p), 'sha256':sha256(p),'bytes':p.stat().st_size})
    job=json.loads((raw/'jobbank-catalogue.json').read_text())['result']
    # Resource order is not assumed chronological. Parse the English resource title.
    eligible=[]
    for r in job['resources']:
        if r.get('format','').upper()=='CSV' and 'en' in r.get('language',[]):
            try: date=datetime.strptime(r['name'].split(' Job Postings')[0],'%B %Y')
            except ValueError: continue
            eligible.append((date.strftime('%Y-%m'),r))
    latest=sorted(eligible,reverse=True)[:months]
    selected=[]
    for month,en in latest:
        # Both language resources share the English catalogue name.
        for r in job['resources']:
            if r['name']==en['name'] and r.get('format','').upper()=='CSV':
                lang=r.get('language',[''])[0]
                if lang in ('en','fr'):
                    p=raw/f'jobbank-{month}-{lang}.csv'
                    alias=raw/f'jobbank-{lang}.csv'
                    if month==latest[0][0] and alias.exists() and not p.exists(): alias.rename(p)
                    receipt=download(r['url'],p,refresh)
                    receipt.update(kind='jobbank',month=month,language=lang,resource_id=r['id'],licence=LICENCE)
                    selected.append(receipt); print(f'Fetched Job Bank {month} {lang}: {receipt["bytes"]:,} bytes',flush=True)
    oasis=json.loads((raw/'oasis-catalogue.json').read_text())['result']
    for index in (0,1,2,3):
        r=oasis['resources'][index]
        # Validate catalogue content rather than silently trusting resource positions.
        expected='Taxonomy' if index<2 else 'Skills'
        if expected not in r['name'] or r.get('format','').upper()!='CSV':
            raise ValueError('OaSIS resource ordering changed; review catalogue')
        receipt=download(r['url'],raw/f'oasis-{index}.csv',refresh)
        receipt.update(kind='oasis_taxonomy' if index<2 else 'oasis_ratings',language=r['language'][0],resource_id=r['id'],licence=LICENCE,version='2025 v1.0')
        selected.append(receipt)
    # WDS endpoint returns the canonical download URL. No guessed mirror.
    endpoint='https://www150.statcan.gc.ca/t1/wds/rest/getFullTableDownloadCSV/14100287/en'
    r=requests.get(endpoint,timeout=60); r.raise_for_status(); meta=r.json()
    if meta.get('status')!='SUCCESS':raise ValueError('Statistics Canada WDS failed')
    (raw/'lfs-download.json').write_text(json.dumps(meta,indent=2))
    receipt=download(meta['object'],raw/'lfs.zip',refresh)
    receipt.update(kind='lfs',table='14-10-0287-01',api=endpoint,licence='https://www.statcan.gc.ca/en/reference/licence')
    selected.append(receipt)
    manifest={'schema_version':1,'verified_at_utc':datetime.now(timezone.utc).isoformat(),
              'months': [m for m,_ in latest], 'sources':receipts+selected}
    # Make portable paths relative to the repository.
    for x in manifest['sources']:x['path']=str(Path(x['path']).relative_to(root))
    (root/'data/source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    return manifest

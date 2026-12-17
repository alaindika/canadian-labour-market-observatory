"""Check the portable release's real output hashes and record local evidence."""
from pathlib import Path
import hashlib,json,platform,sys,sqlite3,importlib.metadata as md,xml.etree.ElementTree as ET
from observatory.fetch import sha256

ROOT=Path(__file__).resolve().parents[1]
r=ROOT/'reports';summary=json.loads((r/'build_summary.json').read_text())
for name,expected in summary['outputs'].items():
    assert sha256(ROOT/'data/processed'/name)==expected,name
with sqlite3.connect(ROOT/'data/processed/observatory.sqlite') as c:
    assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    dbcounts={name:c.execute('SELECT count(*) FROM '+name).fetchone()[0] for name in ('postings','concepts','ratings','lfs','coverage')}
suite=ET.parse(r/'junit.xml').getroot()
suites=suite.findall('testsuite') if suite.tag=='testsuites' else [suite]
assert all(int(x.attrib.get('failures',0))+int(x.attrib.get('errors',0))==0 for x in suites)
counts={k:sum(int(x.attrib.get(k,0)) for x in suites) for k in ('tests','failures','errors','skipped')}
assert all(x['changes']==0 for x in summary['refresh_comparison'])
browser=json.loads((r/'browser_test.json').read_text());assert browser['status']=='PASS'
versions={n:md.version(n) for n in ['pandas','numpy','scikit-learn','scipy','plotly','streamlit','requests','pytest','reportlab']}
receipt={'release':'0.2.0','data_verified_date':'2026-12-17','status':'PASS','platform':platform.platform(),'python':platform.python_version(),
         'tests':counts,'database_rows':dbcounts,'same_snapshot_rebuild_changes':summary['refresh_comparison'],
         'software_versions':versions,'browser':browser,
         'visual_review':'English/French PDF one-page renders and desktop/mobile HTML screenshots inspected',
         'portable_extraction_test':(r/'portable_test.txt').read_text().strip(),
         'raw_replication_verification':json.loads((r/'raw_replication_verification.json').read_text())['status'],
         'remote_ci_executed':False,'published_repository':False,'cloud_deployment':False,
         'model_inference_performed':False,'human_gold_annotation_performed':False,
         'limitations':['Windows instructions provided; execution tested on Linux','No paid services or cloud provisioning','Raw full downloads excluded from portable archive; processed snapshots included']}
(r/'verification.json').write_text(json.dumps(receipt,indent=2))
# A complete output inventory, excluding this self-referential checksum file.
lines=[]
for p in sorted(ROOT.rglob('*')):
    rel=p.relative_to(ROOT)
    if any(x in rel.parts for x in ('.venv','tmp','__pycache__','.pytest_cache')) or any(x.endswith('.egg-info') for x in rel.parts):continue
    if not p.is_file() or str(rel).startswith('data/raw/') or p.name in ('SHA256SUMS','verification.log'):continue
    lines.append(sha256(p)+'  '+str(rel))
(ROOT/'SHA256SUMS').write_text('\n'.join(lines)+'\n')
print(json.dumps(receipt,indent=2))

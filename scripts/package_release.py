from pathlib import Path
import zipfile,shutil
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'output/canadian-labour-market';OUT.mkdir(parents=True,exist_ok=True)
archive=OUT/'Canadian_Labour_Market_Observatory_Source.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in sorted(ROOT.rglob('*')):
        rel=p.relative_to(ROOT)
        if any(x in rel.parts for x in ('.venv','tmp','__pycache__','.pytest_cache','.git')) or any(x.endswith('.egg-info') for x in rel.parts):continue
        if not p.is_file():continue
        if str(rel).startswith('data/raw/') and (p.name.startswith('jobbank-2026') or p.name in ('lfs.zip','lfs-download.json')):continue
        z.write(p,str(Path(ROOT.name)/rel))
for src,dest in [('Canadian_Labour_Market_Observatory.html','Canadian_Labour_Market_Observatory.html'),('Analytical_Brief_EN.pdf','Canadian_Labour_Market_Brief_EN.pdf'),('Note_Analytique_FR.pdf','Canadian_Labour_Market_Brief_FR.pdf')]:shutil.copy2(ROOT/'reports'/src,OUT/dest)
print(archive,archive.stat().st_size)

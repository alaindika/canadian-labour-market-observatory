import argparse,json
from pathlib import Path
from .fetch import fetch_sources
from .pipeline import build

def main():
    p=argparse.ArgumentParser(description='Reproducible Canadian labour-market evidence')
    p.add_argument('command',choices=['fetch','build','refresh']);p.add_argument('--root',default='.')
    p.add_argument('--months',type=int,default=3);a=p.parse_args()
    if a.command in ('fetch','refresh'):fetch_sources(Path(a.root),a.months,refresh=a.command=='refresh')
    if a.command in ('build','refresh'):print(json.dumps(build(a.root),indent=2,ensure_ascii=False))

if __name__=='__main__':main()

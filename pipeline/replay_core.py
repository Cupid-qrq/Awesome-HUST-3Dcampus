"""Clean local test. Model sources and input subsets are copied into a new subdirectory.
This keeps a partial build from overwriting the working copy of the campus.
"""
from pathlib import Path
import shutil,subprocess,sys,json,hashlib,datetime
from offline import manifest,check
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    name='proof-build-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    dst=ROOT/'.work'/name
    dst.mkdir(parents=True)
    (ROOT/'.work/checks').mkdir(exist_ok=True)
    check()
    pinned=manifest()
    for sub in ['sources','pipeline']:
        shutil.copytree(ROOT/sub,dst/sub,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    print('Staging',dst,flush=True)
    subprocess.run([sys.executable,'-B','-u','pipeline/rebuild.py','mesh','exchange'],cwd=dst,check=True)
    report=[]
    for sub in ['viewer/data','models']:
        for p in sorted((dst/sub).glob('*')):
            if not p.is_file():continue
            src=ROOT/sub/p.name
            if src.exists():
                a=sha(src)
            elif sub=='viewer/data' and p.name in pinned:
                a=pinned[p.name]['sha256']
            else:
                raise FileNotFoundError(src)
            b=sha(p)
            report.append(dict(file=sub+'/'+p.name,master=a,replay=b,identical=a==b,sizes=[src.stat().st_size,p.stat().st_size]))
    print('Identical',sum(row['identical']for row in report),'/',len(report),flush=True)
    print('Differences',[v['file']for v in report if not v['identical']],flush=True)
    (ROOT/'.work/checks/replay.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    if len(report)!=42 or not all(r['identical'] for r in report):
        raise SystemExit('The clean build differs from the shipped model.')
if __name__=='__main__':main()

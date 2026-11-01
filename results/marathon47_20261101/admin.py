"""Non-scientific static/pin/delivery tools, all CPU covered by admin reserve."""
print('M47_ADMIN_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent; ROOT=BASE.parents[1]
for k in ('TMPDIR','TEMP','TMP'): os.environ[k]=str(BASE/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(BASE/'generated/cache')
import ast,json,hashlib,subprocess,datetime,runpy
def git(*args): return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=ROOT)
def pin(p): return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def main():
    mode=sys.argv[1]
    if mode=='static':
        for f in ('science.py','supervise.py','admin.py'): ast.parse((BASE/f).read_text(),filename=f)
        print('PASS static syntax; no scientific construction executed')
    elif mode=='pins':
        commit=git('rev-parse','HEAD').decode().strip()
        files=['PROTOCOL.md','PROOFS.md','BUDGET_PROOF.md','science.py','supervise.py','admin.py','REPRODUCE.md']
        sources={f:dict(**pin(BASE/f),git_blob=git('rev-parse',commit+':results/marathon47_20261101/'+f).decode().strip()) for f in files}
        dump(BASE/'FROZEN_PINS.json',dict(original_freeze=commit,original_commit_utc=git('show','-s','--format=%cI',commit).decode().strip(),
             commit_object=git('cat-file','commit',commit).decode(),sources=sources,
             bootstrap=pin(ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py')))
        print(commit)
    elif mode=='manifest':
        files=[p for p in (BASE/'generated').rglob('*') if p.is_file()]
        dump(BASE/'GENERATED_MANIFEST.json',dict(files={str(p.relative_to(BASE)):pin(p) for p in sorted(files)},
             total_bytes=sum(p.stat().st_size for p in files)))
    elif mode=='artifact':
        runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
    elif mode=='map':
        runpy.run_path(str(ROOT/'scripts/build_research_map.py'),run_name='__main__')
    else: raise ValueError(mode)
if __name__=='__main__': main()

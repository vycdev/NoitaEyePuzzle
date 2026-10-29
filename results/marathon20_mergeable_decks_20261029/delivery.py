from common import *
import ast
def main():
    clock('7 before delivery validation')
    from study import pins
    pins()
    ps=read('SCREEN_VALIDATION.json')['runtime_reads'];closure=[]
    for p in ps:
        z=pin(p);rel=Path(p).relative_to(ROOT)
        if not Path(p).is_relative_to(OUT) and rel.suffix in ['.py','.cjs','.json']:
            original=subprocess.check_output(['git','show','HEAD:'+str(rel)],cwd=ROOT)
            assert hashlib.sha256(original).hexdigest()==z['sha256'],rel
            z['unchanged_tracked_HEAD']=True
        closure.append(z)
    save('INPUT_CLOSURE.json',dict(files=closure,closure_recorded_after_audit=True,tracked_historical_inputs_equal_HEAD=True,books_pre_draw_pinned=True,producer_code_pre_draw_pinned=True))
    for p in OUT.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
    for p in OUT.glob('*.cjs'):subprocess.run(['node','--single-threaded','--v8-pool-size=1','--check',str(p)],check=True,env=env(),capture_output=True)
    final=read('FINAL_VERDICT.json');assert final['verdict']=='PARTIAL' and final['advanced']==0
    assert read('SELECTION.json')['advanced']==[] and not (OUT/'MAIN.json').exists() and not (OUT/'PILOT.json').exists()
    assert read('INDEPENDENT_AUDIT.json')['status']=='PASS'
    n=read('CATALOG.json');assert n['total']==12 and n['scoped_new']>=6 and len(n['personas'])>=4
    report=(ROOT/'notes/MARATHON20_MERGEABLE_DECKS_20261029.md').read_text()
    for a in ARMS:assert '|'+a+' /' in report
    for phrase in ['373,360,320','23152974019/68719476736','3/10','5/16','not run','no readable Eye']:
        assert phrase.lower() in report.lower(),phrase
    # All recorded stream seals are still exact; inspect only own declared files.
    for z in read('SCREEN_CLOSED_SEAL.json')['pins']:assert pin(z['path'])==z
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().split('\0')
    allowed=lambda s:s.startswith('results/marathon20_mergeable_decks_20261029/') or s in ['notes/MARATHON20_MERGEABLE_DECKS_20261029.md','notes/pending/step317_IDEAS_ROWS.md']
    assert all(allowed(s) for s in staged if s)
    r=subprocess.run([PY,'scripts/check_artifact_budget.py'],cwd=ROOT,env=env(),text=True,capture_output=True);assert r.returncode==0,r.stdout+r.stderr
    save('CHECKS.json',dict(status='PASS',syntax_python=True,syntax_node=True,producer_seals=True,stream_seals=True,report_counts=True,only_task_owned_staged_paths=True,artifact_budget_stdout=r.stdout,artifact_budget_stderr=r.stderr,map_build='NOT RUN: lane1-owned, as instructed.',source_files_unchanged=True))
    used=clock('7 delivery checkpoint')
    save('DELIVERY.json',dict(status='READY_TO_COMMIT',start_utc=read('START.json')['start_utc'],utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_seconds=used,limit_seconds=14400,workers=1,numerical_threads=1,helpers_running=0,verdict='PARTIAL screen; binding no-advancement stop',main='NOT RUN',checks=pin(OUT/'CHECKS.json')))
if __name__=='__main__':main()

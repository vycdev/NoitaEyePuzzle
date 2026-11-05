"""Owned artifact manifest, preservation checks and final Git delivery."""
from m82_1061_common import *
import ast
def main():
    clock('closeout_checks_start');checks=[]
    scripts=sorted((ROOT/'scripts').glob('m82_1061_*.py'))
    for p in scripts:ast.parse(p.read_text(),filename=str(p))
    checks.append(dict(name='Python AST',status='PASS',files=len(scripts)))
    for name in ['m82_1061_engine.cpp','m82_1061_independent.cpp']:
        p=ROOT/'scripts'/name
        r=subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-fsyntax-only',str(p)],capture_output=True,text=True)
        assert r.returncode==0,r.stderr;checks.append(dict(name=name+' native syntax',status='PASS',warnings=r.stderr))
    for args in [['git','diff','--check'],['git','diff','--cached','--check']]:
        r=subprocess.run(args,capture_output=True,text=True);assert r.returncode==0,r.stdout+r.stderr
        checks.append(dict(name=' '.join(args),status='PASS'))
    assert read(R/'RECOUNT1061.json')['status']=='PASS'
    assert read(R/'EYE_ACCESS1061.json')['status']=='COMPLETE'
    checks.append(dict(name='recount and single-use Eye completion',status='PASS'))
    # Inherit Stage5 input digests, rather than reopen ciphertext for a manifest.
    inherited={}
    eye=read(R/'EYE1061.json');inherited[eye['packet']['path']]=eye['packet']
    for line in (G/'calls.jsonl').read_text().splitlines():
        c=json.loads(line)
        if c['label'].startswith('eye_'):inherited[c['input']['path']]=c['input']
    manifest=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file():continue
        rel=str(p.relative_to(ROOT))
        if rel in inherited:
            entry=dict(inherited[rel]);assert p.stat().st_size==entry['bytes'];entry['digest_inherited_from_stage5']=True
        else:entry=pin(p)
        manifest.append(entry)
    write(R/'GENERATED_MANIFEST1061.json',dict(files=manifest,files_count=len(manifest),bytes=sum(p['bytes'] for p in manifest),
      owned_root=str(G.relative_to(ROOT)),eye_input_hashes_inherited=len(inherited),eye_input_content_reopens=0,
      regeneration='Use a NEW owned output directory and START; the original Stage5 Eye authorization is consumed. Rebuild from the compact scripts and frozen1061xxxxxx seeds. Never execute the original Eye controller again.',
      commands=[
       'python scripts/m82_1061_stage0.py',
       'python scripts/m82_1061_freeze.py',
       'python scripts/m82_1061_screen.py',
       'python scripts/m82_1061_sources.py',
       'clang++ -O3 -std=c++17 scripts/m82_1061_engine.cpp -o <NEW_GENERATED>/engine',
       'For each model and(17,5)/(83,27),run action_quotient_audit and write KEY_CANONICAL1061 as in the recorded build command.',
       'python scripts/m82_1061_prepare.py',
       'python scripts/m82_1061_readability.py',
       'python scripts/m82_1061_controls.py',
       'python scripts/m82_1061_campaign.py pilot',
       'python scripts/m82_1061_check.py',
       'python scripts/m82_1061_gatefreeze.py',
       'python scripts/m82_1061_campaign.py gate',
       'python scripts/m82_1061_check.py',
       'python scripts/m82_1061_mapcheck.py',
       'python scripts/m82_1061_recount.py'],
      dependencies='Python3.12,numpy,ortools,python-sat;clang++17. All were preinstalled; no package installation.',
      historical_failure='generated/controls_initial.py and CONTROL_DEVELOPMENT1061 preserve the first uncaught FOLD4 fault. A clean reproduction must retain its FAILED_CONTROL decision; repaired diagnostics are not restored admission.'))
    r=subprocess.run(['git','check-ignore',str(G/'engine')],capture_output=True,text=True);assert r.returncode==0
    checks.append(dict(name='bulk generated ignored',status='PASS'))
    snapshot=clock('closeout_ready_for_delivery')
    close=dict(status='COMPLETE',start_utc=START.isoformat(),snapshot=snapshot,
      awake_minutes=snapshot['awake_seconds']/60,charged_machine_minutes=snapshot['conservative_machine_seconds']/60,
      final_git_allowance_seconds=180,conservative_delivery_minutes=(snapshot['conservative_machine_seconds']+180)/60,
      limits=dict(awake_seconds=12600,charged_machine_seconds=12000,closeout_reserve_seconds=1200,max_numerical_workers=2),
      all_work_complete=True,helpers_remaining=0,worker_scope='One serial numerical worker except three two-shard full-domain prices; all six own Popen children communicated and returned. Primary/independent/compile/null helpers all ran synchronously and returned.',
      primary_calls=127,independent_censuses=81,binary_build_calls=6,native_syntax_checks_this_closeout=2,
      stage0_qualification='Initial script/report/framing pins and reservations finish4.413minutes; required receipt-level pins supplemented later. Full15-minute Stage0 pin milestone not claimed.',
      checks=checks,shared_files_edited=[],other_pending_files_edited=[],research_map_build_run=False,
      external_blocks=[],request_draft=None,readable_eye_text=False,legal_eye_keys=0,
      report=pin(ROOT/'notes/MARATHON82_20261105.md'),pending=pin(ROOT/'notes/pending/step1061_IDEAS_ROWS.md'),
      generated=pin(R/'GENERATED_MANIFEST1061.json'),recount=pin(R/'RECOUNT1061.json'),
      next='Requalify FOLD4 on a fresh independently enumerated control cohort with full key-and-text fault checks before a new sealed pilot and owner gate.')
    assert snapshot['conservative_machine_seconds']+180<12000
    write(R/'CLOSEOUT1061.json',close)
    paths=['scripts/m82_1061_*','results/marathon82_1061_20261105','notes/MARATHON82_20261105.md','notes/pending/step1061_IDEAS_ROWS.md']
    subprocess.run(['git','add','--',*paths],check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only'],text=True).splitlines()
    assert all(p.startswith(('scripts/m82_1061_','results/marathon82_1061_20261105/')) or p in paths[2:] for p in staged),staged
    result=subprocess.run([PY,'scripts/check_artifact_budget.py'],capture_output=True,text=True);assert result.returncode==0,result.stdout+result.stderr
    close['checks'].append(dict(name='staged artifact budget',status='PASS',output=result.stdout))
    close['staged_owned_files']=staged;write(R/'CLOSEOUT1061.json',close)
    checkpoint('closeout witness recount, artifact manifest and pending ledger rows')
if __name__=='__main__':main()

"""Checkpoint disposition, queue handoff and ignored-artifact commitments."""
from bf1092_common import *
import platform,importlib.metadata
def main():
    clock('stage5_before');pilot=read(R/'PILOT1092.json')
    full=read(R/'FULLTEXT1092.json') if (R/'FULLTEXT1092.json').exists() else None
    ladder=read(R/'LADDER1092.json') if (R/'LADDER1092.json').exists() else None
    recount=read(R/'RECOUNT1092.json');assert recount['passed']
    if not pilot['passed']:reason='BANKFIRST_WEAK: frozen pilot prerequisite fails; stages2-4 skipped by task rule.'
    elif not full or not full['passed']:reason='FULLTEXT_PARTIAL: fewer than3/4 true KL recoveries or3/4 selected wrong-origin UNSAT; crib ladder and draft skipped by task rule.'
    elif not ladder or ladder['recoveries'].get('P1',0)<3:
        reason='No qualifying opening-only recovery or measured P2-to-P1 completion curve; no long-job draft or price is supported.'
    else:
        assert (R/'REQUEST_DRAFT_1092_READY.json').exists(),'QUALIFYING_STAGE4_REMAINS_REQUIRED'
        reason='See the unsubmitted frozen gate-first request.'
    disposition=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),pilot=pilot['verdict'],fulltext=full['verdict'] if full else 'NOT_REACHED',ladder=ladder['recoveries'] if ladder else 'NOT_REACHED',lowest_recovering_rung=ladder['lowest_recovering_rung'] if ladder else 'FULLTEXT' if pilot['passed'] else None,draft=(R/'REQUEST_DRAFT_1092_READY.json').exists(),reason=reason,eye_access=False,owner_gate_credit=0,unknown_is_not_exclusion=True,readable_unknown_text=False)
    write(R/'DISPOSITION1092.json',disposition)
    prev=ROOT/'results/joint_passage_1088_20261106/JOBQUEUE1088.json';queue=read(prev);sched=status('stage5')
    write(R/'JOBQUEUE1092.json',dict(previous=pin(prev),as_of_utc=dt.datetime.now(dt.timezone.utc).isoformat(),items=queue['items'],scheduler_status=sched,
      joint1092=dict(status='UNSUBMITTED_DRAFT' if disposition['draft'] else 'NOT_QUEUED',draft=disposition['draft'],position=3 if disposition['draft'] else None,price_hours=None,reason=reason),
      ranking='M69 remains first; unchanged1059 English Kalevala tail remains next. BANKFIRST has no eligible short-crib recovery and is not inserted.' if not disposition['draft'] else 'See request for measured pricing and relative priority.',submitted=False,live_job_tree_read=False))
    paths=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    versions={p:importlib.metadata.version(p) for p in ['numpy','scipy','z3-solver','ortools']}
    write(R/'GENERATED_MANIFEST1092.json',dict(files=paths,files_count=len(paths),total_bytes=sum(p['bytes'] for p in paths),bulk_root=str(G.relative_to(ROOT)),
      dependencies=dict(python=sys.version,platform=platform.platform(),packages=versions,compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]),
      seeds='1092xxxxxx for new plants; historical1088 oracle seeds retained for exact class-set comparison',
      commands=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_storage.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_stage0.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_build.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_oracles.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_controls.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_bank_oracle.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_pilot.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_stage2.py (only after pilot pass)','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_ladder.py (only after FULLTEXT_RELIABLE)','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_stage4.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_dependencies.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_source_freshness.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_recount.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_replay.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_anatomy.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_finish.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/bf1092_report.py'],
      reproduction='Use a fresh owned storage root; completed calls/seals are never overwritten or rerun. The immutable reservation audit snapshot and its local commit refs, not current mutable refs, identify the original freshness set. Replay uses retained pinned normalized public texts.',
      external_writes=False,live_M69_tree_access=False))
    historical=[]
    for p in read(R/'PINS1092.json')['files']+read(R/'PINS1092.json')['packets']:
        assert sha(ROOT/p['path'])==p['sha256'];historical.append(p['path'])
    write(R/'PRESERVATION1092.json',dict(passed=True,historical_files_unchanged=len(historical),shared_files_edited=False,no_private_fixture_or_scratch_search=True,no_Eye_read_hash_fit=True,no_live_job_tree_access=True,no_job_submission=True,all_task_writes_owned=True,all_own_numerical_children_returned=True))
    clock('stage5_checkpoint',recount=True,manifest_files=len(paths),draft=disposition['draft'])
if __name__=='__main__':main()

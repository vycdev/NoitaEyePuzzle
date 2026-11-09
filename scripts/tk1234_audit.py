"""Audit this task's own tracked helpers and unchanged historical pins only."""
from tk1234_common import *
def resource():
    events=[json.loads(s) for s in (R/'CHILDREN1234.jsonl').read_text().splitlines()];events.sort(key=lambda e:e['utc']);active={};peak=0;last=None;intervals=[];seconds=0
    for e in events:
        now=dt.datetime.fromisoformat(e['utc'])
        if last is not None and len(active)>2:
            span=(now-last).total_seconds();seconds+=span;intervals.append(dict(start=last.isoformat(),end=now.isoformat(),seconds=span,tracked_children=[dict(tag=t,pid=p) for t,p in active]))
        key=(e['tag'],e['pid'])
        if e['action']=='launch':assert key not in active;active[key]=e
        else:assert key in active;del active[key]
        peak=max(peak,len(active));last=now
    replay_overlaps=[];replay_seconds=0
    if (R/'INPUT_REPRODUCTION1234.json').exists():
        replay=read(R/'INPUT_REPRODUCTION1234.json');clocks=[json.loads(s) for s in (R/'CLOCK1234.jsonl').read_text().splitlines()];begin=dt.datetime.fromisoformat(replay.get('started') or next(e['utc'] for e in clocks if e['stage']=='public_input_reproduction'));end=dt.datetime.fromisoformat(replay['utc'])
        # Replay was an in-process numerical helper, not a registered solver
        # child; intersect its recorded lifetime with two-child intervals.
        live={};prior=None
        for e in events:
            now=dt.datetime.fromisoformat(e['utc'])
            if prior is not None and len(live)>=2:
                lo=max(begin,prior);hi=min(end,now)
                if hi>lo:
                    span=(hi-lo).total_seconds();replay_seconds+=span;replay_overlaps.append(dict(start=lo.isoformat(),end=hi.isoformat(),seconds=span,solver_tags=[t for t,p in live]))
            key=(e['tag'],e['pid'])
            if e['action']=='launch':live[key]=e
            else:live.pop(key,None)
            prior=now
    dump('RESOURCE_AUDIT1234',dict(utc=utc(),tracked_solver_launches=sum(e['action']=='launch' for e in events),tracked_solver_reaps=sum(e['action']=='reaped' for e in events),unreaped=[dict(tag=t,pid=p) for t,p in active],peak_registered_solver_children=peak,registered_over_two_seconds=seconds,intervals=intervals,input_replay_overlap_seconds=replay_seconds,input_replay_overlap_intervals=replay_overlaps,scope='Launch-to-reap intervals conservatively include already-exited children awaiting the controller poll. Replay lifetime uses only this task’s clock and replay receipt. No unrelated process or operating-system power/event log is read.',qualification='A local naming-oracle helper crossed the automaticStage2pilot-to-two-case transition. Later the input-replay helper overlapped two fresh pilots. These violate the two-worker target; exact conservative intervals are retained. The sandbox denied an attempted stop of the own Hall pilot; it completed at its original cap with no key. A prior metadata map/test helper also overlapped two children; its duration was not instrumented. After those controllers finished, all numerical phases use one exclusive repository-local dispatch lock and at most two workers within each phase. No gate or Eye result receives credit.'))
    assert not active,'TASK_OWNED_SOLVER_CHILDREN_STILL_ACTIVE'
def pins():
    f=read(R/'PINS1234.json');rows=[]
    for p in f['pins']:
        raw=subprocess.check_output(['git','show',p['commit']+':'+p['path']]);current=(ROOT/p['path']).read_bytes();assert sha(raw)==p['sha256'] and raw==current;rows.append(p)
    for p in f['A27_v3']:assert pin(ROOT/p['path'])==p
    frozen=read(R/'STAGE2_FREEZE1234.json');assert pin(ROOT/frozen['engine_binary']['path'])==frozen['engine_binary'];assert pin(ROOT/'scripts/tk1234_stage2.py')==frozen['script'];assert pin(ROOT/'scripts/tk1234_model.py')==frozen['model']
    dump('PRESERVATION1234',dict(utc=utc(),status='PASS',pins=rows,A27_v3=f['A27_v3'],frozen_stage2_binary=frozen['engine_binary'],frozen_stage2_script=frozen['script'],frozen_stage2_model=frozen['model'],AGENTS_changed=False,Eye_payload_reads=0,Eye_fits=0,gates=0))
def manifest():
    import importlib.metadata
    clock('generated_manifest',True);rows=[];versions={}
    for name in ('numpy','scipy','python-sat','ortools','z3-solver'):
        try:versions[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:versions[name]='not installed'
    for p in sorted(G.rglob('*')):
        if p.is_file():rows.append(pin(p))
    dump('GENERATED_MANIFEST1234',dict(utc=utc(),files=rows,total_bytes=sum(p['bytes'] for p in rows),observed_closeout_dependencies=dict(python=sys.version,platform=sys.platform,packages=versions,clang=subprocess.check_output(['clang++','--version'],text=True),json_header=pin(G/'include/json.hpp')),regeneration='Public source qualification/reservation: scripts/tk1234_stage0.py; exact native build: scripts/tk1234_build.py; comparisons: scripts/tk1234_build_anneal.py,tk1234_build_local.py,tk1234_build_hall.py,tk1234_build_param.py. Inputs only: python -B scripts/tk1234_reproduce.py --destination generated/tk1234/reproduction_NEW. This replays full-size source packets without original answer reads or a solver call. Small finite fixtures and fault/null mutations are specified in tk1234_oracle.py and tk1234_controls.py; historical outputs are not silently rerun.',seeds=read(R/'RESERVATIONS1234.json')['seeds']))
def keys():
    from tk1234_model import verify
    clock('independent_returned_key_audit',True);rows=[];characters=0
    for rp in sorted(R.glob('CALL_*.json')):
        r=read(rp);out=read(ROOT/r['output']['path']);p=read(ROOT/r['input']['path'])
        for key in out['keys']:
            verify(p,key)
            for name,value in p.get('fixed_key',{}).items():assert key[name]==value
            if 'fixed_T' in p:assert key['T']==p['fixed_T']
            if 'fixed_q' in p:assert key['q']==p['fixed_q']
            characters+=sum(map(len,key['plaintext']))
        rows.append(dict(tag=r['tag'],keys=len(out['keys']),output_sha256=pin(ROOT/r['output']['path'])['sha256']))
    dump('RETURNED_KEY_AUDIT1234',dict(utc=utc(),status='PASS',rows=rows,characters=characters,keys=sum(r['keys'] for r in rows),physical_scalar_and_pull_reencryption=True,all_supplied_key_bindings_checked=True,Eye_reads=0))
if __name__=='__main__':globals()[sys.argv[1]]()

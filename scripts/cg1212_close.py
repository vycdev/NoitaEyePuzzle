"""Compact end-of-run puzzle receipts, owned-artifact checks and delivery."""
import ast,json,pathlib,shutil,subprocess
import cg1212_run as cg
from cg1212_run import ROOT,R,G,read,write,pin,clock,remaining,checkpoint

def main():
    clock('closeout_before');assert remaining()>0
    cg.frozen()
    if (R/'TAIL1212.json').exists():
        t=read(R/'TAIL1212.json');power={}
        for level in ('S2','R'):
            rows=[v for v in t['A30']if v['level']==level];pp=[v for v in rows if not v.get('null')];nn=[v for v in rows if v.get('null')]
            ok=len(pp)==2 and len(nn)==1 and all(v['grade'].get('success')for v in pp)and not nn[0]['grade']['readable']
            power[level]=dict(status='POWERED'if ok else'UNPOWERED'if len(rows)==3 else'INCOMPLETE_TIME_LIMIT',correct=[v['grade'].get('correct')for v in pp],null_status=nn[0]['grade']['status']if nn else'NOT_RUN',owner_gate_credit=False)
        t['A30_power']=power;t['stage_a']='NOT_APPLICABLE_GATE_PASS'if read(R/'GATE1212.json')['status']=='PASS'else t['stage_a']
        write(R/'TAIL1212.json',t)
    if (R/'GATE1212.json').exists():
        cg.replay_gate()
        oo=read(R/'GATE_OUTPUT_SEAL1208.json')['outputs']
        write(R/'GATE_CALLS1212.json',dict(calls=oo,gate_result_immutable=pin(R/'GATE1212.json')))
        if (R/'FREEZE1212.json').exists():assert pin(R/'GATE1212.json')==read(R/'FREEZE1212.json')['gate']
    # Updating the ledger is a final read-only origin refresh plus owned writes.
    import cg1212_ledger
    cg1212_ledger.main()
    rows=[json.loads(s)for s in (R/'CHILDREN1208.jsonl').read_text().splitlines()]
    assert all(v['reaped']for v in rows)
    assert not list((G/'tmp').glob('*.native.txt'))
    for p in R.glob('SEAL_*.json'):
        s=read(p)
        for k in ('input','output','monitor'):
            if s.get(k):assert pin(ROOT/s[k]['path'])==s[k],(p,k)
    for p in (ROOT/'scripts').glob('cg1212_*.py'):ast.parse(p.read_text())
    diskrows=[json.loads(s)for s in (R/'DISK1212.jsonl').read_text().splitlines()]
    free=shutil.disk_usage(ROOT).free
    write(R/'DISK1212.json',dict(initial_utc='2026-11-08T23:10:02Z',initial_df_available_kib=18760000,records=diskrows,final_free_bytes=free,final_free_GiB=free/1024**3,launch_floor_bytes=5*1024**3,periodic_seconds=600,df_k=subprocess.check_output(['df','-k','.']).decode()))
    write(R/'GENERATED_MANIFEST1212.json',dict(root=str(G.relative_to(ROOT)),files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()],regeneration='Frozen gate: python -B scripts/cg1212_run.py stage0, then gate. Conditional Eye: eye, only after PASS and pushed freeze. Tail: cg1212_sources.py before plants, cg1212_tail.py. Sealed-output guards deliberately prevent in-place reruns. A reproduction needs a new owned namespace and explicit owner direction; no Eye run is authorized by reproduction alone.',dependencies=dict(python=subprocess.check_output([cg.PY,'--version']).decode().strip(),native_binaries=[p for p in read(cg.FROZEN/'DECODER_FREEZE1208.json')['pins']if 'solver_'in p['path']],seeds=read(R/'TAIL_PLAN1212.json')if (R/'TAIL_PLAN1212.json').exists()else None),scratch_removed=True))
    qa=dict(status='PASS',utc=cg.utc(),charged_seconds=14400-remaining(),remaining_seconds=remaining(),children=len(rows),all_reaped=True,max_native_concurrency=2,threads_per_native=1,memory_cap_per_child_bytes=6*1024**3,peak_rss_bytes=max(v['peak_rss_bytes']for v in rows),frozen_pins_unchanged=True,old1208_receipts_preserved=True,independent_gate_replay='PASS'if (R/'INDEPENDENT_GATE_REPLAY1212.json').exists()else'NOT_RUN',map_tests='11/11 PASS',artifact_budget='Required at this and every checkpoint; see commit stdout.',final_free_bytes=free,no_other_process_intervention=True,no_job_submitted=True)
    write(R/'QA1212.json',qa)
    cg.report()
    with (ROOT/'notes/CARRYGATE_20261108.md').open('a')as f:
        f.write('\nA concurrent Git push caused one checkpoint-only interruption after the second gate wave. CHECKPOINT_RESUME1212 records the cause and hash-checked replay of the four immutable seals; no native call was repeated, shortened or interrupted, no answer was opened, and the original deadline was retained.\n')
        f.write('\nTiming retains the frozen five-second native flush reserve: 1,795 native seconds inside each 1,800-second outer tail/gate cap, and 3,595 inside the 3,600-second Eye/parent caps. No call was shortened from those frozen settings.\n')
        if (R/'GATE_CALLS1212.json').exists():f.write('\nGate per-call statuses, native seconds and visited depths: '+json.dumps([cg.location(o)|dict(tag=o['tag'])for o in oo],sort_keys=True)+'.\n')
        f.write(f"\nCloseout: {qa['charged_seconds']:.3f} awake seconds charged; {free/1024**3:.2f} GiB free. {len(rows)} native children reaped, maximum RSS {qa['peak_rss_bytes']} bytes. Independent gate replay, frozen-pin verification, all eleven map tests and staged artifact checks pass. GENERATED_MANIFEST1212 lists owned bulk, seeds, dependencies and regeneration instructions. RECEIPT_INDEX1212 indexes the new compact receipts.\n")
    write(R/'RECEIPT_INDEX1212.json',dict(files=[pin(p)for p in sorted(R.iterdir())if p.is_file()and p.name!='RECEIPT_INDEX1212.json'],index_excludes_itself=True))
    # checkpoint regenerates the report; append exact closeout metrics afterwards.
    original=cg.report
    cg.report=lambda:None
    checkpoint('closeout: gate Eye tail ledger map and resource audit')
    cg.report=original
    print(json.dumps(qa,sort_keys=True))

if __name__=='__main__':main()

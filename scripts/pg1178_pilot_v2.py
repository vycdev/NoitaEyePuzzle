"""Conditional-Hall filter validation and fresh measured menu forecast."""
from pg1178_filter_v2 import *
from pg1178_controls import main as rerun_controls
import shutil

def oracle_case(seed):
    rng=random.Random(seed);n=5;ph=[];ds=[rng.randrange(1,32) for _ in range(n)]
    for p in range(2):
        support=np.zeros((3,n,2),dtype=np.uint64)
        for k in range(3):
            for g in range(n):support[k,g,0]=rng.randrange(1,32)
        ph.append((list(range(n)),list(range(3)),support))
    exact=set()
    for ids in itertools.product(range(3),repeat=2):
        for q in itertools.permutations(range(n)):
            if all(ds[g]>>q[g]&1 and all(int(ph[p][2][ids[p],g,0])>>q[g]&1 for p in range(2)) for g in range(n)):exact.add((ids,q))
    base=G/f'menu/oracle_v2_{seed}.bin';solver.write_binary(base,n,ph,ds)
    # Compare complete key sets with the unchanged1174 native solver as well.
    native=G/f'outputs/oracle_v2_{seed}.json';solver.native_run(base,native,5,'all');full=read(native)
    actual={(tuple(s['ids']),tuple(s['q'])) for s in full['solutions']};assert actual==exact
    rr,mon=filter_batch([], [dict(id=str(seed),crib=[])],f'oracle_v2_{seed}',15,base)
    assert not exact or rr[0]['status']!='UNSAT'
    return dict(seed=seed,exact_solutions=len(exact),full_status=full['status'],filter=rr[0],pass_sound=True,monitor=mon)

def main():
    clock('stage3_v2_start');gate=read(R/'OWNER_GATE1178.json');assert gate['status'].startswith('PASS')
    old=read(R/'MENU_PILOT1178.json');write(R/'MENU_PILOT_BASELINE1178.json',old)
    snapshot=G/'pinned/baseline_controls';snapshot.mkdir(parents=True,exist_ok=True)
    for p in (G/'outputs').glob('control_*'):shutil.copy2(p,snapshot/p.name)
    write(R/'CONTROLS_BASELINE1178.json',read(R/'CONTROLS1178.json'))
    rerun_controls();build()
    with ThreadPoolExecutor(max_workers=2) as pool:oracles=list(pool.map(oracle_case,range(1178210000,1178210120)))
    write(R/'PREFILTER_ORACLES_V2_1178.json',dict(cases=120,rows=oracles,pass_sound=True,exact_SAT=sum(r['exact_solutions']>0 for r in oracles)))
    arms,stats=menu_entries(gate['rung']);true=[]
    for i,c in enumerate(gate['cohorts']):
        a=read(ROOT/c['answer']['path']);e=dict(id=f'TRUE{i}',crib=crib_for(a,gate['rung']))
        rr,mon=filter_batch(a['ciphertext'],[e],f'pilot_v2_true_{i}')
        assert rr[0]['status']!='UNSAT';true.append(dict(case=i,filter=rr[0],monitor=mon))
    a=read(ROOT/gate['cohorts'][0]['answer']['path']);base=G/'menu/pilot_decoys.base.bin'
    decoys=arms['decoy'][:64];filtered,monitor=filter_batch(a['ciphertext'],decoys,'pilot_v2_decoys',base=base)
    # Separate64wrong-crib validation cases have an explicit local physical
    # contradiction: one of two equal same-clock glyphs is assigned a new letter.
    # This gives a complete full-solver comparison without calling capped decoys
    # an empirical soundness proof. The64decoy measurements remain unchanged.
    faults=[]
    for i in range(64):
        crib=[r.copy() for r in crib_for(a,gate['rung'])];t=i%8;delta=1+i//8
        assert a['ciphertext'][0][t]==a['ciphertext'][1][t]
        crib[1][t]=(crib[1][t]+delta)%27
        faults.append(dict(id=f'FAULT{i}',crib=crib))
    fr,fm=filter_batch(a['ciphertext'],faults,'pilot_v2_faults',base=base);assert all(r['status']=='UNSAT' for r in fr)
    fault_rows=[]
    for offset in range(0,64,2):
        calls=pair_calls([dict(name='POLEFIX17',ct=a['ciphertext'],crib=e['crib']) for e in faults[offset:offset+2]],[f'pilot_v2_fault_full_{i}' for i in range(offset,offset+2)],15)
        for i,(o,r) in zip(range(offset,offset+2),calls):
            assert o['status']=='UNSAT';r.update(index=i,prefilter=fr[i]);fault_rows.append(r)
    rows=old['wrong_crib_rows'];survivors=[r for r,f in zip(rows,filtered) if f['status']!='UNSAT'];rate=len(survivors)/64
    per_entry=monitor['seconds']/64
    full_mean=sum((600 if r['status']=='CAPPED' else r['monitor']['seconds']) for r in survivors)/len(survivors) if survivors else 0
    per_cost=per_entry+rate*full_mean;preparation=old['preparation'];fixed=3*preparation['seconds']+15
    maxcount=min(len(arms['real']),len(arms['decoy']));fitting=[m for m in range(1,maxcount+1) if fixed+(2*m+512)*per_cost/2<=2700];m=max(fitting,default=0)
    raw_prefix=4096 if m==len(arms['real']) else arms['real'][m]['original_index'] if m else 0
    parent=[];seen=set()
    for e in arms['null64']+arms['real']:
        s=tuple(tuple(r) for r in e['crib'])
        if s in seen:continue
        seen.add(s);parent.append(e)
        if len(parent)==256:break
    write(G/'menu/SELECTED_V2_1178.json',dict(real=arms['real'][:m],decoy=arms['decoy'][:m],parent=parent))
    result=dict(status='PASS',version=2,rung=gate['rung'],true_crib_survivals=len(true),true_controls=true,wrong_crib_calls=64,full_verdicts=dict(collections.Counter(r['status'] for r in fault_rows)),wrong_crib_rows=fault_rows,decoy_full_comparison=pin(R/'MENU_PILOT_BASELINE1178.json'),prefilter_verdicts=dict(collections.Counter(r['status'] for r in filtered)),survivors=len(survivors),survivor_rate=rate,per_entry_seconds=per_entry,measured_full_survivor_seconds=full_mean,preparation=preparation,prefilter_monitor=monitor,menu_size=m,menu_feasible=m>0,raw_prefix_count=raw_prefix,unique_counts=stats,decoy_size=m,parent_entries_each=256,forecast_wall_seconds=fixed+(2*m+512)*per_cost/2,forecast_rule='Largest ordered prefix fitting45minutes using64decoy measured filter time and survivor fraction; measured full survivor time or600s charge for a15s-capped survivor. No cap reserve for rejected entries. A zero menu means the mandatory512parent calls alone do not fit.',selected=pin(G/'menu/SELECTED_V2_1178.json'),prefilter_build=pin(R/'PREFILTER_BUILD_V2_1178.json'),oracle=pin(R/'PREFILTER_ORACLES_V2_1178.json'),Eye_reads=0)
    write(R/'MENU_PILOT_V2_1178.json',result);write(R/'MENU_PILOT1178.json',result)
    clock('stage3_v2_complete',menu_size=m,prefilter_seconds=per_entry,survivors=len(survivors),menu_feasible=m>0);checkpoint('stage3 conditional Hall soundness controls and measured menu sizing')
if __name__=='__main__':main()

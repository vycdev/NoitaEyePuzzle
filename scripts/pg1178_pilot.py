"""Synthetic-only filter calibration and a measured45-minute menu forecast."""
from pg1178_filter import *
from pg1178_controls import main as rerun_controls

def main():
    clock('stage3_start');gate=read(R/'OWNER_GATE1178.json');assert gate['status'].startswith('PASS')
    if gate['rung']=='R':
        write(R/'MENU_PILOT1178.json',dict(status='NOT_APPLICABLE_R',menu_size=0,prefilter=None));checkpoint('stage3 R gate needs no literal menu');return
    rerun_controls();build();arms,stats=menu_entries(gate['rung'])
    true=[]
    for i,c in enumerate(gate['cohorts']):
        a=read(ROOT/c['answer']['path']);e=dict(id=f'TRUE{i}',crib=crib_for(a,gate['rung']))
        rr,mon=filter_batch(a['ciphertext'],[e],f'pilot_true_{i}')
        assert rr[0]['status']!='UNSAT';true.append(dict(case=i,filter=rr[0],monitor=mon))
    a=read(ROOT/gate['cohorts'][0]['answer']['path']);entries=arms['decoy'][:64]
    assert len(entries)==64
    base,preparation=setup_filter(a['ciphertext'],'pilot_decoys')
    filtered,monitor=filter_batch(a['ciphertext'],entries,'pilot_decoys',base=base)
    rows=[]
    for offset in range(0,64,2):
        clock('stage3_wrong_crib_pair_before',offset=offset)
        calls=pair_calls([dict(name='POLEFIX17',ct=a['ciphertext'],crib=e['crib']) for e in entries[offset:offset+2]],[f'pilot_wrong_{i}' for i in range(offset,offset+2)],15)
        for i,(o,r) in zip(range(offset,offset+2),calls):
            reject=filtered[i]['status']=='UNSAT'
            assert not(reject and o['status']=='SAT'),('unsound prefilter',i)
            # A rejected input must be independently proved UNSAT by full search.
            assert not reject or o['status']=='UNSAT',('rejection not reproduced',i,o['status'])
            r.update(index=i,prefilter=filtered[i]);rows.append(r)
    survivors=[r for r in rows if r['prefilter']['status']!='UNSAT'];rate=len(survivors)/64
    # Use measured total per-entry time, including native-supervisor overhead;
    # preparation is charged separately for Eye and two parent-null packets.
    per_entry=monitor['seconds']/64
    full_mean=(sum((600 if r['status']=='CAPPED' else r['monitor']['seconds']) for r in survivors)/len(survivors)) if survivors else 0
    per_cost=per_entry+rate*full_mean;fixed=3*preparation['seconds']+15
    maxcount=min(len(arms['real']),len(arms['decoy']))
    fitting=[m for m in range(1,maxcount+1) if fixed+(2*m+512)*per_cost/2<=2700]
    m=max(fitting,default=0)
    # Largest raw ordered prefix represented by the chosen distinct cribs.
    raw_prefix=4096 if m==len(arms['real']) else (arms['real'][m]['original_index'] if m else 0)
    parent=[];seen=set()
    for e in arms['null64']+arms['real']:
        s=tuple(tuple(r) for r in e['crib'])
        if s in seen:continue
        seen.add(s);parent.append(e)
        if len(parent)==256:break
    assert len(parent)==256
    selection=dict(real=arms['real'][:m],decoy=arms['decoy'][:m],parent=parent)
    write(G/'menu/SELECTED1178.json',selection)
    result=dict(status='PASS',rung=gate['rung'],true_crib_survivals=len(true),true_controls=true,wrong_crib_calls=64,full_verdicts=dict(collections.Counter(r['status'] for r in rows)),wrong_crib_rows=rows,prefilter_verdicts=dict(collections.Counter(r['status'] for r in filtered)),survivors=len(survivors),survivor_rate=rate,per_entry_seconds=per_entry,measured_full_survivor_seconds=full_mean,preparation=preparation,prefilter_monitor=monitor,menu_size=m,raw_prefix_count=raw_prefix,unique_counts=stats,decoy_size=m,parent_entries_each=256,forecast_wall_seconds=fixed+(2*m+512)*per_cost/2,forecast_rule='Largest ordered deduplicated prefix fitting45minutes on2workers using64-decoy measured filter time and survivor fraction; measured full survivor times, with a15s-capped pilot survivor charged600s; no worst-case reserve for every menu item. Zero measured survivors is an estimate, not a guaranteed upper bound; actual unrun work is declared.',selected=pin(G/'menu/SELECTED1178.json'),Eye_reads=0)
    write(R/'MENU_PILOT1178.json',result);clock('stage3_complete',menu_size=m,prefilter_seconds=per_entry,survivor_rate=rate);checkpoint('stage3 sound filter validation and measured menu sizing')
if __name__=='__main__':main()

"""STERN17 parent root traces, with receipt collection after each replay."""
from jc1215_root_only_engine import *
FIELDS=['global_settings','alias_skips','prefilter_tested','prefilter_rejected','relaxation_survivors','nodes','branches','memo_hits']
def main():
    name='M1_STERN17';clock('STERN_root_location');watch(True);publication();j=job_path();state=read(j/'PROGRESS.json');assert 'eye_'+name in state['completed'],'Frozen Eye verdict not yet available'
    cfg=next(x for x in read(ROOT/'results/m1red_1210_20261108/FREEZE_JOB1210.json')['runtime']['designs'] if x['name']==name);eye=read(j/f'calls/eye_{name}.json');parents=read(j/f'calls/parent_{name}.json')['parents'];rows=[]
    for i,p in enumerate(parents):
        tag=f'ROOT_ONLY_{name}_PARENT{i}'
        available=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()-RESERVE-25
        if available<30 and not (R/f'SEAL_{tag}.json').exists():
            rows.append(dict(parent=i,tag=tag,instrumented=dict(status='NOT_RUN_TIME'),frozen=None,exact_counter_agreement=None));continue
        cap=max(1,min(420,int(available)));o=call(dict(config=cfg,ct=p['ct']),cap,tag,True);actual_cap=read(R/f'CALL_{tag}.json')['cap'];rows.append(dict(parent=i,tag=tag,replay_cap=actual_cap,instrumented=o,frozen=None,exact_counter_agreement=None))
        save(eye,rows,j)
    save(eye,rows,j);clock('STERN_root_location_complete');checkpoint('STERN17 root-only parent traces and frozen verdict comparison')
def save(eye,rows,j):
    state=read(j/'PROGRESS.json')
    for r in rows:
        tag=f'eye_M1_STERN17_null{r["parent"]}'
        if tag in state['completed']:
            old=read(j/f'calls/{tag}.json');r['frozen']=old;o=r['instrumented'];r['same_frozen_counters']={f:o.get(f)==old.get(f) for f in FIELDS};r['exact_counter_agreement']=old['status']=='UNSAT' and o['status']=='ROOT_REJECTED' and all(r['same_frozen_counters'].values())
    known=[r['frozen'] for r in rows if r.get('frozen')];all_known=len(known)==4
    comparable=all_known and all(o['status']!='CAPPED' for o in known)
    same_stage=all(o.get('branches')==eye.get('branches')==0 and (o.get('nodes',0)>0)==(eye.get('nodes',0)>0) for o in known) if comparable else None
    same_counts=all(all(o.get(f)==eye.get(f) for f in FIELDS) for o in known) if comparable else None
    dump('ROOT_LOCATION1215_M1_STERN17',dict(utc=utc(),Eye_existing_receipt=eye,parents=rows,Eye_bytes_opened=0,same_stage_as_parents=same_stage,same_counts_as_parents=same_counts,known_frozen_parent_verdicts=len(known),parent_receipts_pending=not all_known,Eye_first_empty_constraint='Not emitted in the frozen receipt; Eye-byte replay forbidden',Eye_stage='offset domain/Hall pruning' if eye.get('branches')==0 and eye.get('nodes',0)>0 else 'prefilter' if eye.get('branches')==0 else 'plaintext search or cap',root_only=True))
if __name__=='__main__':main()

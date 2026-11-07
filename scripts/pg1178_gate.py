"""Equal-budget owner puzzle-recovery gate, all eight outputs sealed first."""
from pg1178_common import *

def main():
    clock('stage2_start');check_pins();rung=read(R/'LADDER1178.json')['Lstar'];cap=900 if rung=='R' else 600
    books=[x['book'] for x in read(R/'SOURCES1178.json')['books'][4:8]]
    freeze=dict(design='POLEFIX17',rung=rung,plant_cap_seconds=cap,null_cap_seconds=cap,plant_seeds=list(range(1178400000,1178400004)),null_seeds=list(range(1178450000,1178450004)),source_books=books,source_rule='Unchanged1174 continuous normalized prose windows and exact36-pair opening tree; no source joins',crib_rule=read(R/'LADDER_FREEZE1178.json')['crib_rule'],decoder_pins=pin(R/'PINS1178.json'),ladder=pin(R/'LADDER1178.json'),success='At least3of4 >=1007/1027; every remaining difference certified by legal-key exact re-encryption of every body. Nulls all UNSAT or CAPPED with no returned output.3of4 is marginal. Report UNSAT count. First capped null rerun once at double cap as supplemental only, frozen verdict unchanged.',selection='Unchanged1174 first complete witness; no language ranking',null_law='Unchanged1174 independent4-cell block permutations after49; same opening crib, per-body histogram and first49 fixed',seal='All8 output files and input hashes committed before grading; single-executor procedural separation, no OS-enforced blind claim',workers=2,threads_per_worker=1,cap_scope='Solver preparation plus native search; equal outer15-second preparation/import grace for both arms',scripts=[pin(ROOT/'scripts'/n) for n in ('pg1178_common.py','pg1178_worker.py','pg1178_gate.py')])
    write(R/'GATE_FREEZE1178.json',freeze);freeze_commit=checkpoint('GATE_FREEZE1178 equal plant null caps before generation')
    cohorts=[]
    for i in range(4):
        c=source.produce('POLEFIX17',1178400000+i,books[i],f'gate_{i}');a=read(ROOT/c['answer']['path'])
        ct,cert=nulls.parent_null(a['ciphertext'],1178450000+i);p=G/f'inputs/gate_parent_{i}.json';write(p,dict(ct=ct,certificate=cert));c['null']=pin(p);cohorts.append(c)
    write(R/'GATE_INPUT_SEAL1178.json',dict(cohorts=cohorts,freeze_commit=freeze_commit));outputs=[]
    for null in (False,True):
        for offset in (0,2):
            clock('stage2_pair_before',null=null,offset=offset)
            specs=[]
            for i in range(offset,offset+2):
                a=read(ROOT/cohorts[i]['answer']['path']);ct=read(ROOT/cohorts[i]['null']['path'])['ct'] if null else a['ciphertext']
                specs.append(dict(name='POLEFIX17',ct=ct,crib=crib_for(a,rung)))
            calls=pair_calls(specs,[f'gate_{i}'+('_null' if null else '') for i in range(offset,offset+2)],cap)
            for i,(o,r) in zip(range(offset,offset+2),calls):r.update(null=null,case=i);outputs.append(r)
            write(R/'GATE_PROGRESS1178.json',dict(outputs=outputs))
    write(R/'GATE_OUTPUT_SEAL1178.json',dict(outputs=outputs,grading_not_started=True));clock('stage2_all_outputs_sealed');seal_commit=checkpoint('gate all eight outputs sealed before grading')
    for r in outputs[:4]:
        o=read(ROOT/r['output']['path']) if r.get('output') and r['monitor']['reason']=='EXIT' else dict(status='CAPPED')
        r['grade']=grade(o,read(ROOT/cohorts[r['case']]['answer']['path']))
    for r in outputs[4:]:
        o=read(ROOT/r['output']['path']) if r.get('output') else {}
        r['null_output_absent']=not(o.get('plaintext') or o.get('key') or o.get('solutions'))
        if o.get('plaintext'):
            print('GATE_NULL_RETURNED_TEXT',json.dumps([''.join(ABC[a] for a in row) for row in o['plaintext']]),flush=True)
    good=sum(x['grade']['success'] for x in outputs[:4]);ns=[r['status'] for r in outputs[4:]]
    ok=good>=3 and all(r['status'] in ('UNSAT','CAPPED') and r['null_output_absent'] for r in outputs[4:])
    result=dict(rung=rung,status=('PASS_MARGINAL' if good==3 else 'PASS') if ok else 'FAIL',successes=good,correct=[r['grade']['correct'] for r in outputs[:4]],null_status=ns,null_UNSAT=ns.count('UNSAT'),null_CAPPED=ns.count('CAPPED'),outputs=outputs,cohorts=cohorts,freeze_commit=freeze_commit,seal_commit=seal_commit)
    write(R/'OWNER_GATE1178.json',result);clock('stage2_gate_graded',status=result['status'],correct=result['correct'],null_status=ns);checkpoint('stage2 equal budget gate '+result['status'])
    capped=next((r for r in outputs[4:] if r['status']=='CAPPED'),None)
    if capped:
        i=capped['case'];a=read(ROOT/cohorts[i]['answer']['path']);ct=read(ROOT/cohorts[i]['null']['path'])['ct']
        if remaining()>2*cap+180:
            o,r=call(dict(name='POLEFIX17',ct=ct,crib=crib_for(a,rung)),f'gate_null_supplemental_{i}',2*cap)
            write(R/'SUPPLEMENTAL_NULL1178.json',dict(case=i,cap=2*cap,result=r,frozen_gate_unchanged=True))
        else:write(R/'SUPPLEMENTAL_NULL1178.json',dict(case=i,status='UNRUN_TIME_LIMIT',required_cap=2*cap,frozen_gate_unchanged=True))
    clock('stage2_complete');checkpoint('stage2 gate supplemental record')
if __name__=='__main__':main()

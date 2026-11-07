"""Frozen naming-hidden ladder and conditional owner gate, one child at a time."""
from m100_1169_common import *
from m100_1169_stage2 import grade
from m100_1169_stage1 import run_control
from m100_1169_readability import score
STAGE_END=START+dt.timedelta(seconds=9900)

def room(cap):return (STAGE_END-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+20

def crib_for(rung,answer):
    ct=answer['ciphertext'];pt=answer['plaintext'];crib=[[None]*len(r) for r in pt]
    for b,row in enumerate(crib):
        for t in range(min(len(row),24)):
            if rung in ('C24','C12') and t<min(24 if rung=='C24' else 12,OPEN[b]):row[t]=pt[b][t]
            if rung=='M24' and len({r[t] for r in ct})==1:row[t]=pt[b][t]
    return None if rung=='R' else crib

def produce(name,case,gate=False):
    books=[b['book'] for b in read(R/'SOURCES1169.json')['books']];seed=(1169400000 if gate else 1169100000)+case;ns=(1169450000 if gate else 1169150000)+case;tag=('gate' if gate else 'ladder')+'_'+name+'_'+str(case)
    ans=G/f'answers/{tag}.json';inp=G/f'inputs/{tag}.json';spec=G/f'inputs/build_{tag}.json';out=G/f'outputs/build_{tag}.json'
    write(spec,dict(name=name,book=books[case+4 if gate else case],seed=seed,seconds=90,answer=str(ans),input_path=str(inp)))
    mon=run_control('scripts/m100_1169_cohort.py',[spec,out],'source_'+tag)
    if mon['final']['reason']!='EXIT' or not out.exists():return dict(status='SOURCE_CALL_INCOMPLETE',monitor=mon)
    source=read(out)
    if source.get('status')!='PASS':return dict(status='SOURCE_CAP',source=source)
    parent=read(inp)['ct'];np=G/f'inputs/null_build_{tag}.json';no=G/f'outputs/null_build_{tag}.json';write(np,dict(parent=parent,seed=ns))
    nm=run_control('scripts/m100_1169_nulls.py',[np,no],'null_source_'+tag)
    null=read(no) if no.exists() and nm['final']['reason']=='EXIT' else dict(status='CAPPED')
    return dict(status='PASS',name=name,case=case,seed=seed,null_seed=ns,answer=str(ans),input=str(inp),source=source,null=pin(no) if no.exists() else None,null_status=null['status'],null_monitor=nm['final'])

def call(name,rung,packet,case,null=False,cap=600,gate=False):
    tag=('gate' if gate else 'ladder')+'_'+name+'_'+rung+'_'+str(case)+('_null' if null else '')
    if not room(cap):return dict(status='UNRUN_TIME_LIMIT',reason='The declared Stage3 awake boundary leaves less than the full frozen call cap plus delivery reserve.',cap=cap)
    if packet.get('status')!='PASS':return dict(status='UNRUN_SOURCE_INCOMPLETE',source=packet)
    answer=read(packet['answer']);ct=answer['ciphertext']
    if null:
        if packet['null_status']!='PASS':return dict(status='UNRUN_NULL_CONSTRUCTOR_CAP')
        ct=read(ROOT/packet['null']['path'])['ciphertext']
    ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';spec=dict(name=name,ct=ct,crib=crib_for(rung,answer),seconds=cap-10,horizons=True);write(ip,spec)
    clock('ladder_call_before',design=name,rung=rung,case=case,null=null,cap=cap)
    mon=child('scripts/m100_1169_named.py',[ip,op],cap,tag);seal=pin(op) if op.exists() else None
    write(R/f'SEAL_{tag}_1169.json',dict(input=pin(ip),output=seal,monitor=mon))
    out=read(op) if op.exists() and mon['final']['reason']=='EXIT' else dict(status='CAPPED',solved_horizon=0)
    row=dict(status=out['status'],monitor=mon['final'],output=seal,solved_horizon=out.get('solved_horizon',0),prefix_trace=out.get('prefix_trace'),first_death_bracket=out.get('first_death_bracket'))
    if not null and not gate:row['grade']=grade(out,answer)
    elif not null:row['grade_deferred_until_all8_sealed']=True
    else:
        row['unreadable_certified']=out['status']=='UNSAT'
        if out['status']=='SAT':row['A27_v3_report_only']=score(out['plaintext']);row['plaintext_artifact']=seal
    return row

def main():
    clock('stage3_start');survivors=read(R/'DECODE_PROBES1169.json')['survivors']
    protocol=dict(survivors=survivors,rungs=['C24','C12','M24','R'],model='Four exact phase families plus arbitrary shared83-label naming; only probe survivors enter ladder',selection='First exact CP-SAT witness; no language score, book windows or copy equalities in solver',calls=dict(plant=600,R_plant0=900,null=600,source=120),first_plant_wall='A failed first plant makes FULL_POWERED on both impossible; its second plant and nulls are UNRUN_FIRST_PLANT_WALL, not rejected or unreadable. Continue every other rung and design. Remaining time is used for matched-null diagnostics.',schedule='Each design in paid-bits rank order, all four first-plant rungs; complete second plant and both nulls immediately only when the first plant passes. Then next design. Stage3boundary is absolute9900awake seconds; no short-cap substitute.',M24='Plaintext only at t<24 where all nine ciphertext bodies agree at that clock; all other cells blank',powered='Both fresh plants >=1007/1027 with joint legal-key residual equivalence and exact physical re-encryption; both strict matched nulls proved UNSAT (a conservative unreadable certificate)',Lstar_order=['R','M24','C12','C24'],gate='At most ciphertext-only powered rung, fresh4plants/4nulls, >=3/4 owner successes, all nulls UNSAT. All eight outputs sealed before reveal.',seeds=dict(plants=[1169100000,1169100001],nulls=[1169150000,1169150001],gate=list(range(1169400000,1169400004)),gate_nulls=list(range(1169450000,1169450004))),books_gate_indices=[4,5,6,7],code=[pin(ROOT/p) for p in ['scripts/m100_1169_named.py','scripts/m100_1169_models.py','scripts/m100_1169_cohort.py','scripts/m100_1169_source.py','scripts/m100_1169_nulls.py','scripts/m100_1169_stage3.py']],sealing='Single-executor procedural sealing, no independent or OS-enforced blindness')
    write(R/'LADDER_FREEZE1169.json',protocol);checkpoint('stage3 freeze before fresh naming-hidden plants')
    cohorts={}
    for name in survivors:
        cohorts[name]=[produce(name,i) for i in range(2)]
    write(R/'LADDER_INPUT_SEAL1169.json',dict(cohorts=cohorts,inputs_sealed_before_any_decode=True))
    rows=[]
    for name in survivors:
        for rung in ('C24','C12','M24','R'):
            cap=900 if rung=='R' else 600;p0=call(name,rung,cohorts[name][0],0,cap=cap)
            plants=[p0];nulls=[]
            if p0.get('grade',{}).get('success'):
                plants.append(call(name,rung,cohorts[name][1],1))
                for i in range(2):nulls.append(call(name,rung,cohorts[name][i],i,null=True))
            else:
                plants.append(dict(status='UNRUN_FIRST_PLANT_WALL'));nulls=[dict(status='UNRUN_FIRST_PLANT_WALL') for _ in range(2)]
            powered=all(p.get('grade',{}).get('success',False) for p in plants) and all(n.get('unreadable_certified',False) for n in nulls)
            row=dict(id=name,rung=rung,status='FULL_POWERED' if powered else 'WALL',plants=plants,nulls=nulls)
            rows.append(row);write(R/'LADDER1169.json',dict(rows=rows,cohorts=cohorts,Lstar={n:next((r for r in ('R','M24','C12','C24') if any(x['id']==n and x['rung']==r and x['status']=='FULL_POWERED' for x in rows)),None) for n in survivors}))
    # Matched diagnostic nulls for unpowered rungs: same frozen600s cap, only if room.
    for row in rows:
        if row['nulls'][0]['status']=='UNRUN_FIRST_PLANT_WALL' and room(600):row['nulls'][0]=call(row['id'],row['rung'],cohorts[row['id']][0],0,null=True)
    Lstar={n:next((r for r in ('R','M24','C12','C24') if any(x['id']==n and x['rung']==r and x['status']=='FULL_POWERED' for x in rows)),None) for n in survivors}
    write(R/'LADDER1169.json',dict(rows=rows,cohorts=cohorts,Lstar=Lstar))
    gates=[]
    for name,rung in Lstar.items():
        if rung is None:gates.append(dict(id=name,status='NOT_POWERED',gate_cases_generated=0));continue
        if not room(600):gates.append(dict(id=name,status='UNRUN_TIME_LIMIT'));continue
        gate_protocol=protocol|dict(gate_design=name,gate_rung=rung);write(R/f'GATE_FREEZE_{name}_1169.json',gate_protocol);checkpoint('stage3 fresh owner gate freeze '+name)
        packets=[produce(name,i,gate=True) for i in range(4)];outputs=[]
        # call() seals each return; grade is recomputed only after all8seals below.
        for null in (False,True):
            for i in range(4):outputs.append(call(name,rung,packets[i],i,null=null,gate=True))
        write(R/f'GATE_OUTPUT_SEAL_{name}_1169.json',dict(outputs=[o.get('output') for o in outputs]))
        for i,o in enumerate(outputs[:4]):
            if o.get('output') and o.get('monitor',{}).get('reason')=='EXIT':o['grade']=grade(read(ROOT/o['output']['path']),read(packets[i]['answer']))
        good=sum(o.get('grade',{}).get('success',False) for o in outputs[:4]);passed=good>=3 and all(o.get('unreadable_certified',False) for o in outputs[4:]);gates.append(dict(id=name,rung=rung,status='PASS' if passed else 'FAIL',correct=[o.get('grade',{}).get('correct') for o in outputs[:4]],successes=good,outputs=outputs,packets=packets))
    write(R/'OWNER_GATE1169.json',dict(rows=gates,owner_rule='98% plus proven equivalence, >=3/4 fresh plants, all4matched nulls unreadable; exact plaintext if trivial equivalence',gate_credit=any(g['status']=='PASS' for g in gates)))
    clock('stage3_complete',Lstar=Lstar);checkpoint('stage3 naming-hidden ladder and owner gate disposition')
if __name__=='__main__':main()

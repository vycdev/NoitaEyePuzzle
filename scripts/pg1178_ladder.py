"""Frozen fresh two-plant puzzle ladder, synthetic inputs only."""
from pg1178_common import *

def main():
    clock('stage1_start');check_pins()
    freeze=dict(design='POLEFIX17',decoder=pin(ROOT/'scripts/np1174_solver.py'),native=pin(G/'np1174_native'),rungs=['R','C8','C6'],caps=dict(R=900,C8=600,C6=600),null_caps='Identical to plants at each rung',crib_rule='As1174C12: min(Cn,OPEN[body]) letters, where OPEN=[24,24,24,5,9,5,20,20,20]; R supplies none',source=pin(R/'SOURCES1178.json'),reservations=pin(R/'RESERVATIONS1178.json'),powered='Both plants >=1007/1027, every residual certified by a legal exact full-ciphertext witness',weakness_order=['R','C6','C8','C12'],standing_C12='1174 fresh pair, inherited without regrading',wall='A capped plant is WALL at its fixed horizon; no family rejection',workers=2,threads=1,procedural_sealing='Single executor; evaluator answers separate from solver input; no OS-enforced blinding claim')
    write(R/'LADDER_FREEZE1178.json',freeze);checkpoint('stage1 ladder freeze before fresh plants')
    books=read(R/'SOURCES1178.json')['books'];cohorts=[]
    for i in range(2):
        c=source.produce('POLEFIX17',1178100000+i,books[i]['book'],f'ladder_{i}')
        a=read(ROOT/c['answer']['path']);ct,cert=nulls.parent_null(a['ciphertext'],1178150000+i)
        p=G/f'inputs/ladder_parent_{i}.json';write(p,dict(ct=ct,certificate=cert));c['null']=pin(p);cohorts.append(c)
    write(R/'LADDER_INPUT_SEAL1178.json',dict(cohorts=cohorts));rows=[]
    for rung in freeze['rungs']:
        clock('stage1_rung_before',rung=rung)
        cap=freeze['caps'][rung]
        if remaining(4500)<cap+25:
            rows.append(dict(rung=rung,status='UNRUN_TIME_LIMIT',plants=[dict(status='UNRUN'),dict(status='UNRUN')],nulls=[]));continue
        answers=[read(ROOT/c['answer']['path']) for c in cohorts]
        outputs=pair_calls([dict(name='POLEFIX17',ct=a['ciphertext'],crib=crib_for(a,rung)) for a in answers],[f'ladder_{rung}_{i}' for i in range(2)],cap)
        plants=[]
        for i,(o,r) in enumerate(outputs):r.update(plant=i,grade=grade(o,answers[i]));plants.append(r)
        powered=all(p['grade']['success'] for p in plants);ns=[]
        if powered:
            calls=pair_calls([dict(name='POLEFIX17',ct=read(ROOT/c['null']['path'])['ct'],crib=crib_for(answers[i],rung)) for i,c in enumerate(cohorts)],[f'ladder_null_{rung}_{i}' for i in range(2)],cap)
            for i,(o,r) in enumerate(calls):
                r['plant']=i;ns.append(r)
                if o['status']=='SAT':print('NULL_RETURNED_TEXT',json.dumps([''.join(ABC[a] for a in row) for row in o['plaintext']]),flush=True)
        row=dict(rung=rung,status='POWERED' if powered else 'WALL',horizon=cap,plants=plants,nulls=ns);rows.append(row)
        write(R/'LADDER1178.json',dict(rows=rows,cohorts=cohorts));clock('stage1_rung_complete',rung=rung,status=row['status'],counts=[p['grade']['correct'] for p in plants]);checkpoint('stage1 '+rung+' fresh pair and matched nulls')
    ls=next((r for r in freeze['weakness_order'] if r=='C12' or any(x['rung']==r and x['status']=='POWERED' for x in rows)),None)
    write(R/'LADDER1178.json',dict(rows=rows,cohorts=cohorts,Lstar=ls));clock('stage1_complete',Lstar=ls);checkpoint('stage1 ladder complete Lstar '+ls)
if __name__=='__main__':main()

from common726 import *
import analysis726 as A
def decision(rs):
    kills=A.kills(rs);P={r['trial']:r for r in rs if r['id']=='P5_BASE'};K=[r for r in rs if r['id']=='K0'];R=[r for r in rs if r['id']=='R_6_3'];mech={}
    for arm in A.ARMS:
        a=[r for r in rs if r['id']==arm];test=A.sign_lower([r['occupancy_1_4'] for r in a],[P[r['trial']]['occupancy_1_4'] for r in a]);mech[arm]=dict(test=test,passes=test['p']<.01 and test['wins']>test['losses'],eligible=not kills[arm]['kill'])
    eligible=[a for a in A.ARMS if not kills[a]['kill']];passing=[a for a in eligible if mech[a]['passes']]
    chosen=sorted(passing,key=lambda a:(-sum(r['group_corner'] for r in rs if r['id']==a),-kills[a]['J5'],A.ARMS.index(a)))[:2]
    instrument=dict(K0_corners=sum(r['group_corner'] for r in K),R_6_3_corners=sum(r['group_corner'] for r in R));instrument['passes']=instrument['R_6_3_corners']>instrument['K0_corners']
    status='KILLED' if not eligible else 'NO_MECHANISM' if not passing else 'SELECTED' if instrument['passes'] else 'FAILED_CONTROL'
    return dict(status=status,kills=kills,mechanism=mech,chosen=chosen,instrument=instrument,selection='Kills first; paired early decrease p<.01; descending corners, then J5, then frozen menu order; at most2.')
def gap_table(z):
    eye=load(D/'original_EYE_GAPS.json')['pooled'];lines=['|Scope|Arm|Gap|Synthetic pairs|Synthetic opportunities|Synthetic rate|Eye pairs / opportunities|','|---|---|---:|---:|---:|---:|---|']
    for s in ('all','en','fi'):
        for arm in A.ORDER:
            if arm not in z[s]:continue
            v=z[s][arm]
            for g in range(2,13):
                c=v['gap_counts'][str(g)];n=v['gap_opportunities'][str(g)];lines.append(f'|{s}|{arm}|{g}|{c}|{n}|{c/n:.9g}|{eye[str(g)]}/{1027-9*g}|')
    return '\n'.join(lines)+'\n'
def main():
    clock('stage3_pilot_decision_before');rs=list(rows(G/'pilot_rows.jsonl'));d=decision(rs);save('SELECTION.json',d)
    # Canonical rebuild of selection from the serialized rows, in an empty directory.
    empty=G/'pilot_decision_empty';empty.mkdir();save('SELECTION.json',decision(list(rows(G/'pilot_rows.jsonl'))),empty);assert (empty/'SELECTION.json').read_bytes()==(D/'SELECTION.json').read_bytes()
    md=gap_table(load(D/'PILOT_SUMMARY.json'));(D/'PILOT_GAPS.md').write_text(md);(empty/'PILOT_GAPS.md').write_text(gap_table(A.aggregate(list(rows(G/'pilot_rows.jsonl')))));
    assert (empty/'PILOT_GAPS.md').read_bytes()==(D/'PILOT_GAPS.md').read_bytes()
    save('PILOT_DECISION_REBUILD.json',dict(status='PASS',rebuilt=[pin(p) for p in empty.iterdir()]))
    save('STAGE_STATUS.json',dict(stage1='PASS',stage2='PASS',stage3=d['status'],pilot_blocks=256,main_blocks=0))
    clock('stage3_pilot_decision_checkpoint');print(json.dumps(d,indent=2))
if __name__=='__main__':main()

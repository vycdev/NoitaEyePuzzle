"""Frozen serial historical cubes, fresh soft-fault plant and conditional rungs."""
from jp1088_common import *
from jp1088_calls import call
from jp1088_physical import physical
def grade(row,z,seal):
    out=dict(id=row['id'],arm=row['arm'],rung=row['rung'],cube=row['cube'],
             historical_status=row.get('historical_status','NEW'),historical_seconds=row.get('historical_seconds'),
             status=z['status'],seconds=seal['seconds'],call=seal,certificate=None,
             anatomy={k:z[k] for k in ('backend','raw_nodes','graph_nodes','raw_edges','graph_edges','transport_joins',
                      'fold_joins','fold_passes','max_depth','root_open_labels','root_open_actions','root_open_readers',
                      'deepest_open_labels','deepest_open_actions','deepest_open_readers','action_images_never_fixed',
                      'nodes','leaves','exact_matching_calls','soft_priority_uses','path_variables','variables',
                      'build_seconds','transport_constraints','reason_unknown') if k in z})
    if z['status']=='SAT':
        # Output bytes and their SHA have already been sealed by call().
        p=read(ROOT/row['input']['path']);truth=read(ROOT/row['answer'])
        assert physical(z['key'],z['plaintext'])==p['cipher']
        planted=truth['source']['pt'];correct=sum(x==y for x,y in zip(sum(planted,[]),sum(z['plaintext'],[])))
        exact=z['plaintext']==planted
        out['certificate']=dict(exact_plaintext=exact,correct=correct,total=sum(map(len,planted)),
              correct_fraction=correct/sum(map(len,planted)),all_body_reencryption=True,
              residual_ciphertext_equivalence=True,key_digest=digest(z['key']),
              owner_gate_credit=0,scope='same ciphertext under a legal recovered key; full known-text benchmark is not an unknown-text owner gate')
        if row['null']:out['status']='FAILED_CONTROL_NULL_KEY'
        elif correct/sum(map(len,planted))>=.98:out['status']='RECOVERED'
        else:out['status']='SAT_ALTERNATE'
    if out['status']=='UNSAT' and row.get('true_cube') and not row['null']:
        out['status']='FAILED_CONTROL_TRUE_UNSAT'
    return out
def execute(row):
    p=read(ROOT/row['input']['path']);assert sha(ROOT/row['input']['path'])==row['input']['sha256']
    z,seal=call(p,row['id'],row['cap_seconds'],'benchmark')
    result=grade(row,z,seal)
    with (R/'BENCHMARK_ROWS1088.jsonl').open('a') as f:f.write(canon(result)+'\n')
    clock('stage3_call_checkpoint',id=row['id'],status=result['status'],seconds=result['seconds'])
    assert not result['status'].startswith('FAILED_CONTROL'),('FORMULATION_FAILED_CONTROL',result['id'],result['status'])
    return result
def main():
    clock('stage3_before');status('stage3_before')
    fr=read(R/'CODE_FREEZE1088.json')
    for x in fr['files']+[fr['binary']]:assert sha(ROOT/x['path'])==x['sha256'],('FROZEN_CODE_CHANGED',x['path'])
    assert read(R/'FULL_CONTROLS1088.json')['passed'] and read(R/'FINAL_CONTROLS1088.json')['passed'] and read(R/'ORACLES1088.json')['passed']
    proto=read(R/'FORMULATIONS1088.json');assert sha(R/'FORMULATIONS1088.json')==fr['formulations']['sha256']
    plan=copy.deepcopy(proto['calls'])
    for row in plan:
        row['true_cube']=row['arm']!='NULL_L' and row['cube']['origin']==(36 if 'plant0' in row['arm'] else 70)
    fresh=read(R/'FRESH1088.json');p=read(ROOT/fresh['input']['path'])
    plan.append(dict(id='K_fresh1088_soft',arm='K_fresh1088',rung='K_FRESH',input=fresh['input'],answer=fresh['answer']['path'],
                     cube=p['cube'],true_cube=True,null=False,cap_seconds=240,historical_status='NEW'))
    write(R/'BENCHMARK_PLAN1088.json',dict(before_calls=True,rows=plan,driver=pin(Path(__file__)),
          code_freeze=pin(R/'CODE_FREEZE1088.json'),cap_seconds=240,workers=1))
    rows=[]
    for row in plan:
        assert clock('stage3_before_call',id=row['id'])<10800
        rows.append(execute(row))
    closed=[r for r in rows if r['rung']=='K' and r['status'] in ('RECOVERED','SAT_ALTERNATE','UNSAT')]
    if closed:
        for rung in ('P2','P0'):
            for i in range(2):
                assert clock('stage3_before_latent_call',rung=rung,plant=i)<10800-245,'STAGE3_TIME_LIMIT'
                p=read(OLD/f'generated/inputs/plant{i}.json');t=read(OLD/f'generated/answers/plant{i}.json')
                p['crib']=[[-1]*n for n in L];p['fixed']={};p['cube']=dict(origin=t['key']['read'][0],path=[],depth=0)
                if rung=='P2':
                    for b,n in enumerate([48,48,48,10,18,10,40,40,40]):p['crib'][b][:min(n,L[b])]=t['source']['pt'][b][:min(n,L[b])]
                ip=G/'benchmark_inputs'/f'{rung}_plant{i}.json';write(ip,p)
                row=dict(id=f'{rung}_plant{i}',arm=f'{rung}_plant{i}',rung=rung,input=pin(ip),
                         answer=f'results/joint_long_964_20261103/generated/answers/plant{i}.json',
                         cube=p['cube'],true_cube=True,null=False,cap_seconds=240,historical_status='NEW')
                rows.append(execute(row))
    write(R/'BENCHMARK1088.json',dict(completed=True,formulation='TRANSPORT_MATCH',rows=rows,
          latent_advance=bool(closed),latent_skip_reason=None if closed else 'No K/KL origin cube closed; frozen prerequisite absent.',
          no_eye_access=True,one_numerical_worker=True))
    clock('stage3_checkpoint',calls=len(rows),closed_K=len(closed),latent_advance=bool(closed))
if __name__=='__main__':main()

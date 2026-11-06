"""Full-size witness retention, sensitive faults, historical null replay."""
from bf1092_common import *
from bf1092_calls import call
from bf1092_physical import physical,legal
from bf1092_geometry import input_plan
def main():
    clock('stage2_full_controls_before');rows=[]
    for i in range(2):
        p=read(OLD/f'generated/inputs/KL_plant{i}.json');truth=read(OLD/f'generated/answers/plant{i}.json')
        key=truth['key'];pt=truth['source']['pt'];assert physical(key,pt)==p['cipher']
        p['cube']=dict(origin=key['read'][0],path=[],depth=0);p['fixed']=key
        z,s=call(p,f'witness_{i}',60)
        assert z['status']=='SAT', ('WITNESS_LOST',i,z)
        assert physical(z['key'],z['plaintext'])==p['cipher'] and z['plaintext']==pt
        rows.append(dict(name=f'witness_{i}',status='PASS',call=s,graph={k:z[k] for k in ('raw_nodes','graph_nodes','raw_edges','graph_edges','transport_joins','fold_joins','fold_passes')}))
    base=read(OLD/'generated/inputs/K_plant0.json');truth=read(OLD/'generated/answers/plant0.json')
    key=truth['key'];base['cube']=dict(origin=key['read'][0],path=[],depth=0);base['fixed']=key
    for name in ('glyph','origin','reader','action'):
        p=copy.deepcopy(base)
        if name=='glyph':p['cipher'][0][-1]=(p['cipher'][0][-1]+1)%83
        if name=='origin':p['cube']['origin']=(key['read'][0]+1)%83
        if name=='reader':p['fixed']['read'][1]=p['fixed']['read'][0]
        if name=='action':p['fixed']['swaps'][0][0][1]=p['fixed']['swaps'][0][0][0]
        z,s=call(p,'fault_'+name,60)
        # Framing validation can reject a bad glyph before numerical search.
        caught=z['status']=='UNSAT' or z['status']=='FAILED_CONTROL' and 'ciphertext framing failed' in z.get('error','')
        assert caught, ('SENSITIVE_FAULT_NOT_CAUGHT',name,z)
        rows.append(dict(name='fault_'+name,status='PASS_CAUGHT',solver_status=z['status'],call=s))
    write(R/'FULL_CONTROLS1092.json',dict(passed=True,rows=rows,witnesses=2,sensitive_faults=4))
    prior=read(ROOT/'results/joint_passage_1088_20261106/ORACLES1088.json')
    own=read(R/'ORACLES1092.json')
    assert [r['class_set_sha256'] for r in prior['reduced_deck']['cases']]==[r['class_set_sha256'] for r in own['reduced_deck']['cases']]
    assert prior['matching']['cases']==own['matching']['cases']==48
    write(R/'CONTROL_COMPARISON1092.json',dict(passed=True,identical_reduced_class_sets=4,matching_support_cases=48,witnesses=2,sensitive_faults=4,prior=pin(ROOT/'results/joint_passage_1088_20261106/ORACLES1088.json')))
    clock('stage1_controls_checkpoint',passed=True,calls=len(rows))
if __name__=='__main__':main()

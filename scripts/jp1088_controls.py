"""Full-size witness retention, sensitive faults, historical null replay."""
from jp1088_common import *
from jp1088_calls import call
from jp1088_physical import physical,legal
from jp1088_geometry import input_plan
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
    oldrows={z['id']:z for z in read(OLD/'generated/COLLECTED_SLOT1045.json')['rows']}
    arm=next(a for a in read(OLD/'INPUTS.json')['arms'] if a['id']=='NULL_K')
    for origin in (0,1):
        p=read(ROOT/arm['input']);p['cube']=dict(origin=origin,path=[],depth=0)
        oldid=digest(dict(arm='NULL_K',packet=arm['input_sha256'],cube=p['cube']))
        assert oldrows[oldid]['status']=='UNSAT'
        z,s=call(p,f'NULL_K_{origin}',60)
        assert z['status']=='UNSAT', ('NULL_K_REPLAY_NOT_CLOSED',origin,z)
        rows.append(dict(name=f'NULL_K_{origin}',status='PASS',solver_status='UNSAT',
                         historical=oldrows[oldid],call=s))
    write(R/'FULL_CONTROLS1088.json',dict(passed=True,rows=rows,witnesses=2,sensitive_faults=4,historical_UNSAT_replays=2))
    clock('stage2_full_controls_checkpoint',passed=True,calls=len(rows))
if __name__=='__main__':main()

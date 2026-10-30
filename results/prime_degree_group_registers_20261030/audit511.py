"""Independent finite checks, sealed pipeline replay and compact delivery audit."""
from common511 import *
import collections, itertools, subprocess
import numpy as np
import study511 as S
def main():
    clock('stage4_audit_before');print(priority(),flush=True)
    keys=json.loads((D/'CELLS.json').read_text())['cells'];groups=[]
    for k in keys:
        assert len(set(k['read']))==k['A']
        assert all((k['alpha']*y+k['beta'][a])%83!=k['read'][a] for a in range(k['A']) for y in k['read'])
        steps=set(zip([k['alpha']]*k['A'],k['beta']));seen={(1,0)};stack=[(1,0)]
        while stack:
            u,v=stack.pop()
            for a,b in steps:
                g=(u*a%83,(v+u*b)%83)
                if g not in seen:seen.add(g);stack.append(g)
        assert len(seen)==k['generated_order']
        assert {v for u,v in seen}==set(range(83))
        groups.append(dict(id=k['id'],A=k['A'],actual_generated_order=len(seen),universal_no_double=True))
    tiny=[]
    for p in (3,5,7):
        for mult in (1,p-1):
            aa=[1] if mult==1 else list(range(1,p));G=[(a,b) for a in aa for b in range(p)];A=2;count=0
            for read in itertools.permutations(range(p),A):
                valid=[[h for h in G if all((h[0]*y+h[1])%p!=read[x] for y in read)] for x in range(A)]
                count+=len(valid[0])*len(valid[1])*len(G)
            want=p*(p-1)*(len(aa)*(p-A))**A*len(G);assert count==want
            tiny.append(dict(p=p,k=len(aa),tuples=count,formula=want))
    guaranteed=[]
    B=np.arange(83)[:,None];V=np.arange(83)[None,:]
    for k in (1,2,41,82):
        primitive=2;aa=sorted({pow(primitive,82//k*j,83) for j in range(k)});comm=sum(int(np.count_nonzero(((a-1)*V-(c-1)*B)%83==0)) for a in aa for c in aa)
        assert comm==83*(82+k*k)
        guaranteed.append(dict(multiplier_order=k,enumerated_commuting_pairs=comm,noncommuting=(83*k)**2-comm))
    # Actual legal D83 cell witnesses the missing state variable in sigma.
    k=next(k for k in keys if k['id']=='D83_majority' and k['A']==27)
    a,b=next((a,b) for a in range(27) for b in range(27) if k['beta'][a]!=k['beta'][b]);t=(k['beta'][b]-k['beta'][a])%83
    assert t and t!=(-t)%83
    sigma=dict(cell=k['id'],letters=[a,b],same_before_sigma=[1,0],initial_pair_1=[[1,0],[1,0]],initial_pair_2=[[82,0],[82,0]],after_sigma_1=[1,t],after_sigma_2=[1,(-t)%83],closed_chain_on_sigma_alone=False)
    replay=[];chars=0;packets=0
    for stage,n in (('pilot',16),('main',32)):
        clock('stage4_replay_'+stage+'_before');S.checkseal('PILOT_FREEZE511.json' if stage=='pilot' else 'MAIN_FREEZE511.json');g=GEN/stage;dst=GEN/(stage+'_replay.jsonl')
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker511.cjs'),str(g/'jobs.json'),str(dst),str(START.timestamp()+CAP-180)],cwd=ROOT,check=True,env=env(),timeout=max(1,clock(stage+'_replay_generation')-180))
        assert dst.read_bytes()==(g/'packets.jsonl').read_bytes()
        qs=S.rows(dst);by={(q['trial'],q['id']):q for q in qs};ss=[]
        for q in qs:
            if not q['control']:chars+=S.verify(q)
            else:S.null_verify(q,by[q['trial'],q['parent_id']])
            z=S.score(q)
            if not q.get('positive'):ss.append(z)
        assert ss==S.rows(g/'scores.jsonl') and S.aggregate(ss,n)==json.loads((D/(stage.upper()+'_SUMMARY.json')).read_text())
        packets+=len(qs);replay.append(dict(stage=stage,packets=len(qs),packet_bytes='exact',all_score_rows='exact',aggregate='exact',replay_pin=pin(dst)))
        clock('stage4_replay_'+stage+'_checkpoint')
    fixtures=[]
    for q in json.loads((D/'FINALIZER_REHEARSAL.json').read_text())['fixtures']:
        z=json.loads((ROOT/q['fixture']['path']).read_text());assert S.verdict(z['original'],z['null'],z['base'])==z['want'];fixtures.append(z)
    save('FINALIZER_FIXTURES.json',fixtures)
    out=dict(status='PASS',cell_generated_group_checks=groups,tiny_tuple_counts=tiny,independent_G_pair_counts=guaranteed,sigma_counterexample=sigma,replays=replay,packets=packets,original_characters_reencrypted=chars,input_pins_unchanged=True,global_uniform_proof='analytic inequalities with exact negative rational coefficients; source-specific scope preserved',readability='No unknown plaintext recovery attempted; only public supplied synthetic plaintext was decoded.')
    for p in json.loads((D/'INPUTS.json').read_text()):assert pin(ROOT/p['path'])==p,p['path']
    save('AUDIT511.json',out);clock('stage4_audit_checkpoint')
if __name__=='__main__':main()

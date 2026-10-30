"""Exact formal key counts and bounded legal-key existence construction."""
from study644 import *
import itertools

def matching_count(n,k):return math.factorial(n)//(math.factorial(n-2*k)*2**k*math.factorial(k))

def enumerate_matchings(pool,k):
    if not k:yield ();return
    if len(pool)<2*k:return
    a,*rest=pool
    # Leave a unmatched, or choose its unique partner.
    yield from enumerate_matchings(rest,k)
    for i,b in enumerate(rest):
        for tail in enumerate_matchings(rest[:i]+rest[i+1:],k-1):
            yield ((a,b),)+tail

def run():
    clock('stage5_before');t0=time.monotonic();small=[]
    for n in range(6,10):
        v=list(enumerate_matchings(list(range(n)),3));perms=set()
        for pairs in v:
            p=list(range(n))
            for a,b in pairs:p[a],p[b]=p[b],p[a]
            perms.add(tuple(p))
        assert len(v)==len(perms)==matching_count(n,3)
        small.append({'n':n,'k':3,'enumerated':len(v),'distinct_permutations':len(perms),'formula':matching_count(n,3)})
    x=matching_count(41,3);y=matching_count(42,3);per=x*y;deck=math.factorial(83)
    both={(a,b) for a in enumerate_matchings(list(range(7)),3) for b in enumerate_matchings(list(range(8)),3)}
    assert len(both)==matching_count(7,3)*matching_count(8,3)
    count={'status':'CERTIFIED','per_rail':{'41':str(x),'42':str(y)},'per_letter':str(per),'per_letter_bits':math.log2(per),'deck_labelings':str(deck),'deck_bits':math.log2(deck),'formal_total_bits':{str(A):math.log2(deck)+A*math.log2(per) for A in (27,30)},'small_enumerations':small,'two_rail_7_8_count':len(both),'formula':'M(n,3)=n!/((n-6)! 2^3 3!); per letter M(41,3)*M(42,3); formal A-letter labeled key count83! times per_letter^A.','scope':'Fixed reader, S, delay3 and empty initial queue. Pair order and orientation are not key choices; all pairs disjoint, exactlythree per rail. Each partial matching extends to a maximal matching in the632 support. Distinct T gives distinct S*T. Counts are formal legal labeled keys, not identifiable ciphertext classes or inferred secret bits.'}
    save('KEY_COUNT.json',count)
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'reach644.cjs'),str(G/'reach_candidates.json')],check=True,cwd=ROOT,env=env(),timeout=min(900,clock('stage5_reach_before')))
    from scipy.optimize import linear_sum_assignment
    import numpy as np
    attempts=[];found=None;want=[not(t<4 or 8<=t<12) for t in range(25)]
    for q in load(G/'reach_candidates.json'):
        if time.monotonic()-t0>=1700:break
        lk=q['left_key'];rk=q['right_key'];lp=q['left_path'];rp=q['right_path'];fixed={};rev={};bad=False
        # Enforce the full24-symbol opening too, then all25 T1 ticks.
        all_want=[True]*24+want
        for x,y,e in zip(lp,rp,all_want):
            if e:
                face=lk['deck'][x]
                if (y in fixed and fixed[y]!=face) or (face in rev and rev[face]!=y):bad=True;break
                fixed[y]=face;rev[face]=y
        if bad:attempts.append({'trial':q['trial'],'status':'equality_bijection_conflict'});continue
        cost=np.zeros((83,83),dtype=int)
        for x,y,e in zip(lp,rp,all_want):
            if not e:cost[y,lk['deck'][x]]=1
        for y,face in fixed.items():cost[y,:]=1;cost[y,face]=0
        rr,faces=linear_sum_assignment(cost)
        if int(cost[rr,faces].sum()):attempts.append({'trial':q['trial'],'status':'inequality_conflict'});continue
        rk['deck']=faces.tolist()
        from second599 import codec
        l=codec(lk,q['left'])['out'];r=codec(rk,q['right'])['out'];actual=[x==y for x,y in zip(l,r)]
        assert actual==all_want and codec(lk,l,True)['out']==q['left'] and codec(rk,r,True)['out']==q['right']
        for key in (lk,rk):
            assert sorted(key['deck'])==list(range(83)) and key['d']==3 and not key['guard']
            for pairs,U in zip(key['tapes'],key['actions']):
                assert len(pairs)==6 and len(set(x for pair in pairs for x in pair))==12
                assert sum(a in key['rail'] for a,b in pairs)==3
                assert all((a in key['rail'])==(b in key['rail']) for a,b in pairs)
                T0=list(range(83))
                for a,b in pairs:T0[a],T0[b]=T0[b],T0[a]
                assert U==[key['S'][p] for p in T0]
        assert all(x!=y for seq in (l,r) for x,y in zip(seq,seq[1:]))
        found={'left_key':lk,'right_key':rk,'left_plain':q['left'],'right_plain':q['right'],'left_cipher':l,'right_cipher':r,'book':q['book'],'trial':q['trial'],'changes':q['changes'],'equality_mask':actual,'alphabet_size':q['alphabet_size']}
        save('reach_witness.json',found,G);attempts.append({'trial':q['trial'],'status':'constructed'});break
    result={'found':found is not None,'attempts':attempts,'seconds':time.monotonic()-t0,'all25_T1_ticks':found is not None,'common24_opening_enforced':True,'source':'Left is first49 tokens of authenticated632 TB3 public-book source body0, at stated fresh644 trial. Right copies it with two4-symbol edits at24..27 and32..35, taking body1 token when different or next alphabet token otherwise; all edits explicitly saved. This stated source pair is a constructive example, not a random draw from a calibrated prose source prior.','key_pair':'Independent legal R6d3 actions; right initial deck assigned by exact matching. Pair keys may differ, as in612.','qualification':'A constructed legal key pair shows reachability only and says nothing about its rate, same-key reach, or actual Eye keys. A failed bounded search would be unresolved, not an impossibility proof.','witness':pin(G/'reach_witness.json') if found else None}
    save('CONSTRUCTIVE_REACH.json',result);assert time.monotonic()-t0<=1800;clock('stage5_checkpoint')

if __name__=='__main__':run()

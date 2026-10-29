"""Exposed historical packet and finite primitive checks; no fresh sampling."""
import itertools,json,re,sys,random,math
from collections import Counter
from pathlib import Path
from scipy.stats import beta
from independent import common,compose,legal,encode,decode,runs,make_key
from finalizer import decide

ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')
def regex_mask(bits): return [len(x) for x in re.findall('1+',bits)]
def scan(bits):
    out=[]; n=0
    for x in bits+'0':
        if x=='1': n+=1
        elif n: out.append(n); n=0
    return out
def pvalue(d):
    counts=Counter({0:1})
    for x in d:
        if x:
            nxt=Counter()
            for v,c in counts.items(): nxt[v+abs(x)]+=c; nxt[v-abs(x)]+=c
            counts=nxt
    return sum(c for v,c in counts.items() if v>=sum(d))/sum(counts.values())
def checks():
    assert all(scan(''.join(x))==regex_mask(''.join(x)) for n in range(11) for x in itertools.product('01',repeat=n))
    assert runs([[0,1,2,3,4,5],[0,2,2,3,9,5]])==dict(Lmax=2,N4=0,N8=0,RF=2/3,returns=3)
    assert runs([[0,1,2],[0,2,3]])['RF'] is None
    assert runs([[0,1,2,3],[0,2,2,2]],lag=1)['Lmax']==1
    assert runs([[0,1,2,3],[0,2,2,2]],delete=(0,1))['Lmax']==0
    assert pvalue([1]*32)==2**-32
    rows=[dict(trial=i,language='en' if i<16 else 'fi',sr=2,tb3=1,doubles=0,floors=[True]*6) for i in range(32)]
    assert decide(rows)['verdict']=='REPLICATED'
    assert decide([dict(r,sr=1) for r in rows])['verdict']=='NO_REPLICATION_EVIDENCE'
    assert decide([dict(r,floors=[False]*6) for r in rows])['verdict']=='STRUCTURE_FAILURE'
    boundary=[dict(r,floors=[i<4]*6) for i,r in enumerate(rows)]
    assert decide(boundary)['verdict']=='REPLICATED'
    for column in range(6):
        bad=[dict(r,floors=[(i<3 if j==column else True) for j in range(6)]) for i,r in enumerate(rows)]
        assert decide(bad)['verdict']=='STRUCTURE_FAILURE'
    assert decide([dict(r,doubles=1 if i==0 else 0) for i,r in enumerate(rows)])['verdict']=='STRUCTURE_FAILURE'
    for corrupt in (dict(rows[0],sr=None),dict(rows[0],sr=float('inf')),dict(rows[0],trial=1),dict(rows[0],floors=[True]*5)):
        try: decide([corrupt]+rows[1:])
        except ValueError: pass
        else: raise AssertionError('invalid row accepted')
    # A real next-reader collision is forbidden by the fixed-action invariant.
    assert not legal([1,0,2],0,[0,1])
    try: decode([0],[0,1,2],[0,0],[[1,2,0],[1,2,0]])
    except ValueError: pass
    else: raise AssertionError('ambiguous reader collision accepted')
    chosen={199020006,199020000,199020007,199020001}; saved=[]
    path=ROOT/'marathon15_20261029/generated/pilot_packets.jsonl'
    for line in path.open():
        q=json.loads(line)
        if q['trial'] in chosen and q['id'] in ('SR','TB3') and not q['control']: saved.append(q)
    assert len(saved)==8
    for q in saved:
        k=q['key']; read=k['read']; acts=k['actions']
        assert all(legal(a,read[i],read) for i,a in enumerate(acts))
        if q['id']=='SR':
            assert common(k['rings'],k['shuffleCross'])==k['S']
            assert all(compose(k['S'],pairs)==a for pairs,a in zip(k['pairs'],acts))
        for pt,ct in zip(q['pt'],q['S']):
            assert encode(pt,k['deck'],read,acts)==ct
            assert decode(ct,k['deck'],read,acts)==pt
            assert all(x!=y for x,y in zip(ct,ct[1:]))
        for delete in (None,(0,1)):
            got=runs(q['S'],delete); lens=[]; total=0
            for i,j in itertools.combinations(range(9),2):
                if delete==(i,j): continue
                a,b=q['S'][i],q['S'][j]; end=min(len(a),len(b)); d=next((p for p in range(end) if a[p]!=b[p]),end)
                if not 0<d<end: continue
                w=''.join('1' if a[p]==b[p] else '0' for p in range(d+1,min(end,d+65)))
                lens.extend(regex_mask(w)); total+=w.count('1')
            assert got==dict(Lmax=max(lens,default=0),N4=sum(x>=4 for x in lens),N8=sum(x>=8 for x in lens),RF=sum(x for x in lens if x>=2)/total if total else None,returns=total)
        # Permute the entire alphabet key jointly, preserving supplied source.
        order=list(reversed(range(len(read))))
        shuffled_read=[read[i] for i in order]; shuffled_actions=[acts[i] for i in order]
        for pt in q['pt']:
            ciphertext=encode(pt,k['deck'],shuffled_read,shuffled_actions)
            assert decode(ciphertext,k['deck'],shuffled_read,shuffled_actions)==pt
            assert all(x!=y for x,y in zip(ciphertext,ciphertext[1:]))
    base=next(q['key'] for q in saved if q['id']=='TB3')
    generated=make_key(base,218000001)
    assert all(legal(a,generated['read'][i],generated['read']) for i,a in enumerate(generated['actions']))
    assert generated==make_key(base,218000001)
    # Synthetic throwaway source, not a fresh group for the scientific test.
    test=list(range(min(20,len(generated['read'])))); encoded=encode(test,generated['deck'],generated['read'],generated['actions'])
    assert decode(encoded,generated['deck'],generated['read'],generated['actions'])==test
    noise=[]
    for line in (ROOT/'tc_late_onset_20261029/generated/confirm_packets.jsonl').open():
        q=json.loads(line)
        if q['id']=='TB3': noise.append(runs(q['S'])['Lmax'])
    assert len(noise)==256
    r=random.Random(218000000); found=0
    for _ in range(1024):
        d=[min(64,r.choice(noise)+2)-r.choice(noise) for _ in range(32)]
        found+=sum(d)>0 and pvalue(d)<.01
    low=float(beta.ppf(.05,found,1025-found)) if found else 0
    assert low>=.8
    # Exhaustive 8-sign calibration, conditional on fixed nonzero magnitudes.
    mags=[1,1,2,2,3,3,4,4]; ps=[pvalue([v*s for v,s in zip(mags,signs)]) for signs in itertools.product((-1,1),repeat=8)]
    assert sum(p<=.01 for p in ps)/len(ps)<=.01
    return dict(saved_packets=8,roundtrip_characters=sum(sum(map(len,q['pt'])) for q in saved),shuffled_rehearsal_packets=8,saved_ids=sorted(chosen),tiny_masks=sum(2**n for n in range(11)),power=dict(success=found,n=1024,lower95=low,seed=218000000,noise_n=len(noise)),null_signs=256,attainable_p_floor=2**-32)
if __name__=='__main__': print(json.dumps(checks(),indent=2))

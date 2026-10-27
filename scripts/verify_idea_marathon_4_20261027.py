"""Independent representations and source-preservation checks for marathon4.

No new target hypothesis, search setting, threshold or recovery experiment.
"""
from __future__ import annotations
import collections as co, importlib.util, itertools as it, json, math, random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('m4',ROOT/'scripts/idea_marathon_4_20261027.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
OUT=m.OUT

def consistent(bits,d):
    """Gaussian elimination for an order-d binary recurrence, no BM code."""
    piv={}
    for t in range(d,len(bits)):
        a=sum(bits[t-j-1]<<j for j in range(d));b=bits[t]
        while a:
            low=a&-a
            if low not in piv:piv[low]=(a,b);break
            z,c=piv[low];a^=z;b^=c
        else:
            if b:return False
    return True

def explicit_keylog(s,book,pol):
    pressed=[False]*41
    for i,x in enumerate(s):
        if x==82:
            if any(pressed):return False,i,'reset while held'
        else:
            k=(x-(x%2))//2 if book==0 else x-41*(x//41)
            down=(x%2 if book==0 else x//41)==pol
            if down==pressed[k]:return False,i,'repeated press' if down else 'unmatched release'
            pressed[k]=down
    return not any(pressed),len(s),'unreleased final keys' if any(pressed) else 'complete'

def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def kind(S):return tuple(lcp(S[i],S[j]) for i,j in it.combinations(range(len(S)),2))
def enum_capacity(S,n):
    parents=co.defaultdict(set)
    for s in S:
        for j,x in enumerate(s):parents[tuple(s[:j])].add(x)
    total=1
    for p,kids in parents.items():
        a=n if not p else n-1
        for j in range(len(kids)):total*=a-j
    return total

def scalar_nonstation(S):
    out=[]
    for lag in range(2,13):
        for split in [1/3,1/2,2/3]:
            samples=[[],[]]
            for s in S:
                for t in range(16+lag,len(s)):
                    k=int((t-16)/(len(s)-16)>=split);samples[k].append(int(s[t]==s[t-lag]))
            out.append(sum(samples[0])/len(samples[0])-sum(samples[1])/len(samples[1]))
    return out

def main():
    m.clock('Independent verification begins');S=m.seqs();checks={}
    # Every claimed total is independently checked, without new target tests.
    total=0;n=0
    for f,gray in it.product([1,16],[False,True]):
        for s in S:
            vals=[x^(x>>1) if gray else x for x in s[f:]]
            for bit in range(7):
                b=[(x//2**bit)%2 for x in vals];d,c=m.bm(b)
                assert consistent(b,d) and all(not consistent(b,k) for k in range(d))
                total+=d;n+=1
    assert total==m.get('M1_RESULT.json')['details']['test']['target'][0];checks['GF2_full_gaussian_minimality']=n
    for row in m.get('M2_RESULT.json')['details']['rows']:
        for i,s in enumerate(S):
            v=s[row['frame']:];v=v[::-1] if row['reverse'] else v
            assert list(explicit_keylog(v,row['book'],row['press_polarity']))==row['checks'][i]
    checks['independent_key_automata']=144
    for row in m.get('A1_RESULT.json')['details']['rows']:
        s=S[m.NAMES.index(row['message'])][row['frame']:]
        assert sum(s.count(x)!=2 for x in set(s))==row['bad_multiplicities']
    checks['crossing_multiplicity_certificates']=18
    # Exhaust all three-message packets on three/four symbols, group by exact
    # prefix relationships, and compare counted packets with trie products.
    groups=0;packets=0
    for n in [3,4]:
        legal=[s for s in it.product(range(n),repeat=3) if all(a!=b for a,b in zip(s,s[1:]))]
        counts=co.Counter();example={}
        for ss in it.product(legal,repeat=3):
            k=kind(ss);counts[k]+=1;example[k]=ss;packets+=1
        for k,v in counts.items():assert enum_capacity(example[k],n)==v;groups+=1
    for row in m.get('I1_RESULT.json')['details']['rows']:
        assert abs(math.log2(enum_capacity([s[row['frame']:] for s in S],83))-row['bits'])<1e-8
    checks['tiny_prefix_shape_classes']=groups;checks['tiny_enumerated_packets']=packets;checks['full_integer_capacity_products']=2
    # Code lengths calculated arithmetically, independently of strings/parser.
    lengths=[]
    for f in [1,16]:
        vals=[]
        for k in range(-1,7):
            size=3
            for s in S:
                size+=7
                for a,b in zip(s[f:],s[f+1:]):
                    d=b-a
                    while d>41:d-=83
                    while d<-41:d+=83
                    u=2*abs(d)-(d<0)
                    size+=2*((u+1).bit_length()-1)+1 if k<0 else u//(2**k)+1+k
            vals.append(size)
        lengths.append(min(vals))
    assert lengths==m.get('I2_RESULT.json')['details']['test']['target'];checks['arithmetic_codec_lengths']=16
    # Conversion by repeated divmod, no positional digit formula.
    def d3(x):
        z=[]
        for _ in range(3):x,r=divmod(x,5);z.append(r)
        return tuple(reversed(z))
    for a,b in it.product(range(83),repeat=2):assert sum(x!=y for x,y in zip(d3(a),d3(b)))==m.hamming(a,b)
    checks['independent_Hamming_cells']=83**2
    v=[]
    for f in [1,16]:
        dd=[sum(x!=y for x,y in zip(d3(a),d3(b))) for s in S for a,b in zip(s[f:],s[f+1:])]
        v.extend(dd.count(k)/len(dd) for k in [1,2,3])
    assert v==m.get('P2_RESULT.json')['details']['test']['target'];checks['Hamming_feature_cells']=6
    # D4 generated through actual compass vectors and signed rotations.
    vectors=[(0,-1),(1,0),(0,1),(-1,0)];tally=[]
    edges=[e for row in m.maps() for e in row['edges']]
    for lane in it.permutations(range(3)):
        for g in range(8):
            mapping=[]
            for x in range(83):
                ds=[]
                for p in lane:
                    d=d3(x)[p]
                    if d==0:ds.append(0);continue
                    vx,vy=vectors[d-1]
                    if g//4:vx=-vx
                    for _ in range(g%4):vx,vy=-vy,vx
                    ds.append(1+vectors.index((vx,vy)))
                mapping.append(int(''.join(map(str,ds)),5))
            tally.append(sum(mapping[a]==b for a,b in edges))
    assert max(tally)==m.get('P1_RESULT.json')['details']['test']['target'][0];checks['vector_glyph_symmetries']=48
    # Synthetic complete map is perfectly recognized; there is no Eye fit here.
    sym=m.GLYPH_MAPS[1];plant=[(x,sym[x]) for x in range(83) if sym[x]<83]
    assert m.sym_score(plant,list(range(83)))[0]==len(plant);checks['synthetic_glyph_symmetry_edges']=len(plant)
    ss=[s[1:] for s in S];pairs=[]
    for depth in range(max(map(len,ss))):
        groups=co.defaultdict(set)
        for s in ss:
            if depth<len(s):groups[tuple(s[:depth])].add(s[depth])
        for vals in groups.values():pairs.extend(it.combinations(sorted(vals),2))
    assert sorted(map(list,pairs))==sorted(m.get('P3_RESULT.json')['details']['edges']);checks['prefix_sibling_comparisons']=len(pairs)
    # Quantity labels built run-by-run rather than a previous-character update.
    text,source=m.corpus();q=[]
    for c,run in it.groupby(text):
        size=len(list(run));q.extend([0]*size if c==' ' else [1 if c in 'AEIOUYÅÄÖ' else 3]+[2 if c in 'AEIOUYÅÄÖ' else 4]*(size-1))
    assert q==m.quantity(text);checks['independent_quantity_characters']=len(q)
    # Isomorph null invariants, exact legacy blocks including marathon3 witness.
    fixed=m.get('S1_RESULT.json')['details']['fixed_positions']
    for row in m.maps():
        for name,k in [(row['a'],row['i']),(row['b'],row['j'])]:assert set(range(k,k+row['length']))<=set(fixed[name])
    assert set(range(57,88))<=set(fixed['east4']) and set(range(58,89))<=set(fixed['east5'])
    target=scalar_nonstation(S);assert target==m.get('S1_RESULT.json')['details']['test']['target'];checks['independent_change_point_cells']=33
    # Exhaustive tiny Euler trails and their empirical conditional distribution.
    tiny=[0,1,0,2,0,1,2,0];edges=co.Counter(zip(tiny,tiny[1:]));possible=set()
    for mid in set(it.permutations(tiny[1:-1])):
        z=(0,*mid,0)
        if co.Counter(zip(z,z[1:]))==edges:possible.add(z)
    r=random.Random(m.SEED);hist=co.Counter(tuple(m.Euler(tiny).draw(r)) for _ in range(18000));assert set(hist)==possible
    chi=sum((v-18000/len(possible))**2/(18000/len(possible)) for v in hist.values());assert chi<4*len(possible)
    checks['tiny_Euler_possible']=len(possible);checks['tiny_Euler_draws']=18000;checks['tiny_Euler_chi_square']=chi
    # Inclusive randomization arithmetic, every statistical receipt.
    for ident in ['M1','F1','I2','P1','P2','P3','S1']:
        d=m.get(ident+'_RESULT.json')['details']['test'];assert abs(d['p']-(d['exceedances']+1)/(d['null_draws']+1))<1e-15;assert d['bonferroni12']==min(1,12*d['p'])
    checks['pvalue_arithmetic']=7
    for p in m.get('SCOPE.json')['preservation']:assert m.pin(Path(p['path']))==p
    assert m.pin(m.M3)==m.get('SCOPE.json')['marathon3'];checks['preservation_pins']=9
    assert len(m.CAT)==24 and len([x for x in m.CAT if x[5]])==12 and len(set(x[1] for x in m.CAT))==6
    assert all(m.get(x[0]+'_RESULT.json')['elapsed_awake']<1200 for x in m.CAT if x[5])
    result=dict(passed=True,checks=checks,checkpoint=m.clock('Independent verification complete'),note='Same-agent independent representations, not a second-person review or planted-key recovery gate.')
    m.put('VERIFICATION.json',result);print(json.dumps(result))

if __name__=='__main__':main()

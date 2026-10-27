"""Read-only replay audits and descriptive uncertainty; frozen score stays unchanged."""
import csv
import itertools
import json
import math
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import family_discrimination_20261027 as F

def cycles(s):
    seen=set();out=[]
    for i in range(len(s)):
        if i in seen:continue
        j=i;c=[]
        while j not in seen:seen.add(j);c.append(j);j=s[j]
        out.append(c)
    return out

def key_audit(k):
    f=k['declared_family'];a=len(k.get('read',[]));cnt=0
    if k['family'] not in ['near_class','anchor']:return 0
    S=k['S'];r=k['read'];assert sorted(S)==list(range(83));assert len(set(r))==a
    assert not(set(S[p] for p in r)&set(r))
    if f.startswith('cycle83'):assert list(map(len,cycles(S)))==[83]
    if k['family']=='anchor':
        Q=[S.index(p) for p in range(83)];assert Q==k['Q'];assert all(z not in r for z in k['target'])
        if k['variant']=='site':assert len(k['target'])==a and all(z!=Q[p] for p,z in zip(r,k['target']))
        else:assert len(k['target'])==83 and all(z not in [Q[p] for p in r] for z in k['target'])
        # Any possible prior output is outside R after the update, for every input.
        for b in range(a):
            for card in range(83):
                x=Q[r[b]];y=k['target'][b if k['variant']=='site' else card]
                assert x not in r and y not in r and x!=y;cnt+=1
    else:
        kind=f.split('_')[1];active=int(f.split('_')[2]);Q=[S.index(p) for p in range(83)]
        for b,U in enumerate(k['actions']):
            assert sorted(U)==list(range(83))
            assert all(U[p]!=r[b] for p in r);cnt+=len(r)
            T=[Q[p] for p in U];cs=[len(c) for c in cycles(T) if len(c)>1]
            if not k['enabled'][b]:assert cs==[]
            elif kind.startswith('swap'):assert cs==[2]*int(kind[4:])
            elif kind.startswith('cycle'):assert cs==[int(kind[5:])]
            else:
                assert cs==[83];q=T[0];assert q>0 and all(v==(p+q)%83 for p,v in enumerate(T))
            if active==100:assert k['enabled'][b]
    return cnt

def audit(prefix='control_'):
    if prefix=='main':prefix=''
    F.clock('Before key-shape and independent count audit '+prefix);checks=0;packets=0;compared=0;err=0
    for family in F.FAMS:
        rows=F.read(F.GEN/f'{prefix}{family}_oracles.json')
        native=list(csv.DictReader((F.GEN/f'{prefix}{family}_metrics.csv').open())) if prefix in ['', 'rank_'] else None
        for row in rows:
            checks+=key_audit(row['key']);packets+=1
            if native is None:continue
            ct=row['ciphertext'];events={}
            for m,s in enumerate(ct):
                for t in range(F.CUT[m],len(s)):events.setdefault(s[t],[]).append((m,t))
            counts=[0]*167
            for v in events.values():
                for (m,t),(n,u) in itertools.combinations(v,2):
                    d=abs(t-u)
                    if 0<d<167:counts[d]+=1
            raw=[0]*41;opp=[0]*41
            for m,n in itertools.combinations(range(9),2):
                for t in range(F.CUT[m],len(ct[m])):
                    for u in range(F.CUT[n],len(ct[n])):
                        d=abs(t-u)
                        if d<=40:opp[d]+=1;raw[d]+=ct[m][t]==ct[n][u]
            D=(raw[1]/opp[1])/(sum(raw[2:])/sum(opp[2:]));z=native[row['trial']]
            assert counts[83]==int(z['lag83']);de=abs(D-float(z['D']));assert de<1e-12;err=max(err,de);compared+=1
    for p in F.read(F.OUT/'FREEZE.json')['sources']:assert F.pin(p['path'])==p
    label='main' if not prefix else 'rank' if prefix=='rank_' else 'controls'
    F.put(F.OUT/f'AUDIT_{label}.json',dict(status='PASS',packets=packets,key_legality_and_shape_checks=checks,independent_native_count_replays=compared,max_ratio_error=err,frozen_source_pins='PASS',clock=F.clock('Key/count audit checkpoint '+prefix)))

def supplement():
    F.clock('Before descriptive language/interval supplement');rows=[]
    e=F.read(F.OUT/'PROTOCOL.json')['eye']
    for family in F.FAMS:
        raw=list(csv.DictReader((F.GEN/f'{family}_metrics.csv').open()))[256:]
        for lang in ['pooled','en','fi']:
            rr=[r for r in raw if lang=='pooled' or int(r['trial'])%2==int(lang=='fi')];n=len(rr)
            for name,fn in [('cycle',lambda r:float(r['max_z'])<=e['max_z']),('adjacency',lambda r:float(r['D'])>=e['D']),('lag83',lambda r:float(r['z83'])>=e['z83'])]:
                k=sum(map(fn,rr));rows.append(dict(family=family,language=lang,check=name,k=k,n=n,fraction=k/n,wilson_low=F.N.R.wilson(k,n)[0],wilson_high=F.N.R.wilson(k,n)[1]))
    F.csvout(F.OUT/'DIRECTIONAL_INTERVALS.csv',rows)
    params=[]
    for a in [27,30]:
        logfactor=lambda n:math.lgamma(n+1)/math.log(2)
        legalS=2*logfactor(83-a)-logfactor(83-2*a)
        reads=logfactor(83)-logfactor(83-a)
        for base in ['generic','cycle83']:
            s=legalS-(math.log2(83-a) if base=='cycle83' else 0)
            for kind in ['site','card']:
                logtargets=a*math.log2(82-a) if kind=='site' else 83*math.log2(83-2*a)
                params.append(dict(family=f'{base}_anchor_{kind}',alphabet=a,permutation='one legal83-permutation' if base=='generic' else 'one legal83-cycle',read_sites=a,target_sites=a if kind=='site' else 83,initial_deck='identity gauge;83! redundant slot names removed',legal_named_key_bits=s+reads+logtargets,finite_key_count='P(83,A) * legalS * (82-A)^A' if kind=='site' else 'P(83,A) * legalS * (83-2A)^83',legalS='((83-A)!)^2/(83-2A)!' if base=='generic' else '(82-A)!*(83-A)!/(83-2A)!',caveat='Gauge-fixed named parameter count, not identifiable exact key count or demonstrated recovery cost. Further same-text/same-output equivalences can remain.'))
    F.put(F.OUT/'PARAMETER_COUNTS.json',params)
    one=[]
    for a in [27,30]:
        lf=lambda n:math.lgamma(n+1)/math.log(2)
        base=lf(83)+lf(83-a)-lf(83-2*a)
        for s in ['generic','cycle83']:
            for activity in [50,100]:
                pair_choices=83*82//2-a
                bits=base-(math.log2(83-a) if s=='cycle83' else 0)+a*math.log2(pair_choices+(activity==50))
                one.append(dict(family=f'{s}_swap1_{activity}',alphabet=a,common_shuffle='one legal83-permutation' if s=='generic' else 'one legal83-cycle',cycle_coordinates_after_fixing_rotation=82 if s=='cycle83' else None,read_coordinates=a,swap_endpoint_coordinates=2*a,activity_bits=a if activity==50 else 0,coordinate_entry_count=(82 if s=='cycle83' else 83)+3*a,legal_named_tuple_bits=bits,legal_pair_choices_per_letter=pair_choices,initial_deck='identity gauge; no additional83! deck factor',caveat='Permutation/injectivity constraints couple entries. Count names legal parameter tuples, not identifiable keys, source plaintexts, Shannon prior entropy, or recovery complexity; common-factor and observed-text equivalences can remain.'))
    F.put(F.OUT/'ONE_SWAP_PARAMETER_COUNTS.json',one)
    near=[]
    for a in [27,30]:
        lf=lambda n:math.lgamma(n+1)/math.log(2)
        base=lf(83)+lf(83-a)-lf(83-2*a)
        for s in ['generic','cycle83']:
            for kind in ['swap1','swap2','swap3','cycle3','cycle4']:
                q=int(kind[-1]);sites=2*q if kind.startswith('swap') else q
                if kind.startswith('swap'):
                    matching=lambda n,k:math.factorial(n)//math.factorial(n-2*k)//(2**k*math.factorial(k))
                    choices=matching(83,q)-a*matching(81,q-1)
                else:choices=math.prod(range(83-q+1,84))//q-a*math.prod(range(83-q+1,82))
                for activity in [50,100]:
                    bits=base-(math.log2(83-a) if s=='cycle83' else 0)+a*math.log2(choices+(activity==50))
                    near.append(dict(family=f'{s}_{kind}_{activity}',alphabet=a,coordinate_entry_count=(82 if s=='cycle83' else 83)+(1+sites)*a,activity_bits=a if activity==50 else 0,legal_nonidentity_perturbations_per_letter=choices,legal_named_tuple_bits=bits,formula='base=P(83,A)*legalS; multiply (M+identity_allowed)^A. For k disjoint swaps M=matching(83,k)-A*matching(81,k-1). For oriented m-cycle M=P(83,m)/m-A*P(81,m-2). Single83 legalS is generic legalS/(83-A).',caveat='Gauge-fixed legal named tuple count; no uniqueness or recovery-cost claim.'))
    F.put(F.OUT/'NEAR_CLASS_PARAMETER_COUNTS.json',near)
    F.put(F.OUT/'SUPPLEMENT.json',dict(status='COMPLETE',language_interval_rows=len(rows),method='Descriptive Wilson95 intervals and separate language tails on768 untrained packets; no score, source, selection, or survival-rule changes. Shared source coupling across families prevents treating family estimates as independent.',clock=F.clock('Supplement checkpoint')))

def tiny_counts():
    F.clock('Before finite parameter-count audit');rows=[]
    for n,a in [(6,2),(6,3),(7,2)]:
        R=list(range(a));perms=[s for s in itertools.permutations(range(n)) if not(set(s[p] for p in R)&set(R))]
        expected=math.factorial(n-a)**2//math.factorial(n-2*a)
        assert len(perms)==expected
        single=sum(len(cycles(s))==1 for s in perms);assert single*(n-a)==expected
        s=perms[len(perms)//3];letter=0;q=s.index(letter)
        for kind in ['swap1','swap2','swap3','cycle3','cycle4']:
            k=int(kind[-1]);size=2*k if kind.startswith('swap') else k
            if size>n:continue
            good=total=0
            for t in itertools.permutations(range(n)):
                cs=[len(c) for c in cycles(t) if len(c)>1]
                if kind.startswith('swap'):
                    if cs!=[2]*k:continue
                elif cs!=[k]:continue
                total+=1;good+=all(s[t[p]]!=letter for p in R)
            if kind.startswith('swap'):
                m=lambda nn,kk:math.factorial(nn)//math.factorial(nn-2*kk)//(2**kk*math.factorial(kk))
                wanted=m(n,k)-a*m(n-2,k-1)
            else:wanted=math.factorial(n)//math.factorial(n-k)//k-a*math.factorial(n-2)//math.factorial(n-k)
            assert good==wanted,(n,a,kind,good,wanted);rows.append(dict(n=n,A=a,kind=kind,total=total,legal=good))
        outside=[p for p in range(n) if p not in R and p!=q]
        assert len(outside)==n-a-1
        for z in outside:
            T=list(range(n));T[q],T[z]=T[z],T[q];assert all(s[T[p]]!=letter for p in R)
    F.put(F.OUT/'PARAMETER_COUNT_AUDIT.json',dict(status='PASS',rows=rows,method='Exhaustive n6/n7 permutations independently verify legal base/S83-cycle counts and every k1/2/3 matching / oriented3/4-cycle legal perturbation formula; explicit reader-anchored targets pass universal no-double check.',clock=F.clock('Finite count audit checkpoint')))

if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])

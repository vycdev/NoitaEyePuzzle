#!/usr/bin/env python3
"""Independent brute-force verification; synthetic fixtures only."""
import copy, itertools, json, math, random, sys
from pathlib import Path
import rebuild as r
P=Path(__file__).resolve().parent

CACHE={}
def brute(b,ids,minlen=24):
    key=(tuple(tuple(x) for x in b),tuple(ids))
    if key in CACHE:return CACHE[key]
    cuts={i:max([next((k for k,(a,z) in enumerate(zip(b[i],b[j])) if a!=z),min(len(b[i]),len(b[j]))) for j in ids if j<i] or [0]) for i in ids}
    out=[]
    for i,j in itertools.combinations(ids,2):
        x,y=b[i],b[j]
        for off in range(1-len(x),len(y)):
            lo=max(cuts[i],cuts[j]-off,0,-off); hi=min(len(x),len(y)-off)
            prev=-1
            for s in range(lo,hi-23):
                ab={};ba={};e=s
                while e<hi:
                    a,z=x[e],y[e+off]
                    if a in ab and ab[a]!=z or z in ba and ba[z]!=a:break
                    ab[a]=z;ba[z]=a;e+=1
                if e>prev and e-s>=24:
                    eq=sum(x[k]==y[k+off] for k in range(s,e))
                    if eq*4<=e-s and e-s-len(ab)>=3:
                        out.append(dict(i=i,j=j,start=s,other_start=s+off,length=e-s,offset=off,arrows=sorted([a,z] for a,z in ab.items())))
                prev=e
    CACHE[key]=(cuts,out)
    return cuts,out

def verify(b,out):
    if len(out)!=10:return False
    try:
        fullcuts,full=brute(b,list(range(9)))
        for ix,row in enumerate(out):
            removed=None if ix==0 else ix-1;ids=[i for i in range(9) if i!=removed]
            cuts,ps=brute(b,ids)
            assert row['removed']==(None if removed is None else r.NAMES[removed])
            assert {int(k):v for k,v in row['cuts'].items()}==cuts and row['passages']==ps
            assert row['induced']==[p for p in full if p['i'] in ids and p['j'] in ids]
            for kind in ('all','b','bc','subset_bc'):
                masks={i:set() if kind=='all' else set(range(min(len(b[i]),r.CUT[i]))) for i in ids}
                for p in (full if kind=='bc' else ps if kind=='subset_bc' else []):
                    for i,start in ((p['i'],p['start']),(p['j'],p['other_start'])):
                        if i in masks:masks[i].update(range(start,start+p['length']))
                assert row['masks'][kind]=={str(i):sorted(v) for i,v in masks.items()}
                labels=[0]*83; trans=[0]*6806
                for i in ids:
                    for k,a in enumerate(b[i]):
                        if k not in masks[i]:labels[a]+=1
                    for k,(a,z) in enumerate(zip(b[i],b[i][1:])):
                        if k not in masks[i] and k+1 not in masks[i] and a!=z:trans[a*82+z-int(z>a)]+=1
                assert row['histograms'][kind]=={'characters':labels,'transitions':trans}
                assert row['stats'][kind]['characters']==sum(labels) and row['stats'][kind]['transitions']==sum(trans)
                assert row['stats'][kind]['doubles']==sum(1 for i in ids for k in range(1,len(b[i])) if k not in masks[i] and k-1 not in masks[i] and b[i][k]==b[i][k-1])
                for h,key in ((labels,'flat'),(trans,'transition_flat')):
                    n=sum(h);B=len(h)
                    val=None if not n else str(r.Fraction(sum((B*x-n)**2 for x in h),B*n))
                    assert row['stats'][kind][key]==val
            # Independent direct rational centered cross products, pair positions and run traversal.
            hs=[]
            for i in ids:
                v=[0]*83
                for k,a in enumerate(b[i]):
                    if k>=r.CUT[i]:v[a]+=1
                hs.append(v)
            assert row['per_b']=={str(i):h for i,h in zip(ids,hs)}
            n=sum(sum(v) for v in hs)
            from fractions import Fraction
            direct=sum((Fraction(83, n)*2*(Fraction(a,1)-Fraction(sum(x),83))*(Fraction(z,1)-Fraction(sum(y),83)) for x,y in itertools.combinations(hs,2) for a,z in zip(x,y)),Fraction()) if n else None
            assert row['C6']==(str(direct) if direct is not None else None)
            C=[0]*5; O=[0]*5; allruns=[]
            for i,j in itertools.combinations(ids,2):
                x,y=b[i],b[j]; d=next((k for k,(u,v) in enumerate(zip(x,y)) if u!=v), min(len(x),len(y)))
                bit=[]
                if 0<d<min(len(x),len(y)):
                    for lag in range(1,65):
                        if d+lag>=min(len(x),len(y)):break
                        which=next(k for k,(a,z) in enumerate(r.EDGES) if a<lag<=z)
                        O[which]+=1;v=int(x[d+lag]==y[d+lag]);C[which]+=v;bit.append(v)
                bit.append(0);run=0
                for v in bit:
                    if v:run+=1
                    elif run:allruns.append(run);run=0
            lag=row['lag'];assert lag['counts']==C and lag['opportunities']==O
            assert lag['Lmax']==max(allruns,default=0) and lag['N4']==sum(x>=4 for x in allruns) and lag['N8']==sum(x>=8 for x in allruns)
            assert lag['RF']==[sum(x for x in allruns if x>=2),sum(allruns)]
            assert lag['S2']==[sum(C[:4]),sum(O[:4])]
            assert lag['E8']==(str(Fraction(sum(C[:2]),sum(C[:4]))) if sum(C[:4]) else None)
            marg=lag['marginals']; s=sum(C[:4])
            if s and all(O[:4]):
                assert marg[0]==str(Fraction(C[0],s)) and marg[1]==str(Fraction(C[3],s))
                # Weighted slope via pairwise covariance identity, independent centering.
                xx=[2.5,6.5,12.5,24.5]; yy=[math.log((C[i]+0.5)/O[i]) for i in range(4)]
                num=sum(O[i]*O[j]*(xx[i]-xx[j])*(yy[i]-yy[j]) for i in range(4) for j in range(i))
                den=sum(O[i]*O[j]*(xx[i]-xx[j])**2 for i in range(4) for j in range(i))
                assert math.isclose(marg[2],num/den,abs_tol=1e-12,rel_tol=1e-12)
                e=Fraction(C[0]*sum(O[1:4]),O[0]*sum(C[1:4])) if sum(C[1:4]) else None
                f=Fraction(C[3]*sum(O[1:3]),O[3]*sum(C[1:3])) if sum(C[1:3]) else None
                v=str(e/f) if e is not None and f else ('inf' if e and f==0 else None)
                assert marg[3]==v
            else:assert marg==[None]*4
            def midrank(x):
                return [Fraction(sum(2*k+1 for k,v in enumerate(sorted(x)) if v==a),2*x.count(a)) for a in x]
            east=[sum(h[k] for h,i in zip(hs,ids) if i%2==0) for k in range(83)]
            west=[sum(h[k] for h,i in zip(hs,ids) if i%2) for k in range(83)]
            a,z=midrank(east),midrank(west); ma=sum(a)/83; mz=sum(z)/83
            da=sum((x-ma)**2 for x in a);dz=sum((x-mz)**2 for x in z)
            ew=float(sum((x-ma)*(y-mz) for x,y in zip(a,z)))/math.sqrt(float(da*dz)) if da and dz else None
            assert (ew is None and row['EW'] is None) or math.isclose(ew,row['EW'],abs_tol=1e-12,rel_tol=1e-12)
        return True
    except (AssertionError,KeyError,IndexError,TypeError):return False

def fixtures():
    random.seed(279000000);lens=[98,102,117,101,136,123,118,119,113]
    b=[[random.randrange(83) for _ in range(n)] for n in lens];seq=[random.randrange(30) for _ in range(30)]
    b[0][50:80]=seq;b[2][60:90]=[(x+40)%83 for x in seq]
    b[0][:25]=[0]*24+[1];b[1][:25]=[0]*24+[2];b[1][36:49]=b[0][36:49]
    rows=json.loads((P/'generated/pilot.json').read_text()); assert verify(b,rows)
    attacks=[]
    for kind in ['primary_mask','subset_mask','rational','witness','omission','duplication','truncation']:
        x=copy.deepcopy(rows)
        if kind=='primary_mask':x[1]['masks']['bc']['1'].append(999)
        if kind=='subset_mask':x[1]['masks']['subset_bc']['1'].append(999)
        if kind=='rational':x[0]['stats']['b']['flat']='0'
        if kind=='witness':x[0]['passages'][0]['arrows'][0][1]+=1
        if kind=='omission':x.pop()
        if kind=='duplication':x[0]['passages'].append(x[0]['passages'][0])
        if kind=='truncation':x[0]['histograms']['all']['characters'].pop()
        # Re-serialize and hash altered data: detector cannot depend on original hashes.
        import hashlib
        digest=hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
        assert not verify(b,x);attacks.append([kind,digest,'detected'])
    broken=copy.deepcopy(b)
    for k in range(36,49):broken[1][k]=(broken[0][k]+1)%83
    assert r.pairs([b[0],b[1]],[0,1])['Lmax']>=13
    assert r.pairs([broken[0],broken[1]],[0,1])['Lmax']<13
    # Exhaustive pair traversal on binary strings of lengths 1..5 against direct enumerator.
    words=[list(p) for n in range(1,6) for p in itertools.product(range(2),repeat=n)]
    checked=0
    for a in words:
        for z in words:
            d=next((k for k,(u,v) in enumerate(zip(a,z)) if u!=v),min(len(a),len(z)))
            expected=[int(a[d+k]==z[d+k]) for k in range(1,min(64,min(len(a),len(z))-d-1)+1)] if 0<d<min(len(a),len(z)) else []
            got=r.pairs([a,z],[0,1])['pairs'][0][3]
            assert [v for v in got if v is not None]==expected;checked+=1
    assert r.pearson([1]*83)=="0" and r.pearson([0]*83) is None
    assert r.ew({0:[1]*83,1:[1]*83}) is None
    assert r.pairs([[1,2],[1,3]],[0,1])["RF"]==[0,0]
    runs_checked=0
    for n in range(1,9):
        for bits in itertools.product((0,1),repeat=n):
            a=[0,1]+[2]*n; z=[0,3]+[2 if x else 4 for x in bits]
            got=r.pairs([a,z],[0,1]);runs=[len(list(g)) for x,g in itertools.groupby(bits) if x]
            assert (got['Lmax'],got['N4'],got['N8'],got['RF'])==(max(runs,default=0),sum(k>=4 for k in runs),sum(k>=8 for k in runs),[sum(k for k in runs if k>=2),sum(runs)])
            runs_checked+=1
    print(json.dumps({'verification':'PASS','attacks':attacks,'short_pairs':checked,'run_fixtures':runs_checked,'missing_file':'tested in pipeline finalizer'}))
if __name__=='__main__':fixtures()

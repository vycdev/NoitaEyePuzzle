#!/usr/bin/env python3
"""Independent step 459 synthetic preparation. Does not open target or historical drivers."""
import collections, fractions, hashlib, itertools, json, math, random, time
from pathlib import Path
F=fractions.Fraction
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
CUT=[24,24,24,5,9,5,20,20,20]
ROOT=Path(__file__).parent

def digest(x): return hashlib.sha256(x).hexdigest()
def dump(x): return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def check_bodies(b):
    assert isinstance(b,list) and len(b)==9
    assert all(isinstance(x,list) and len(x)>=CUT[i] and all(type(y)==int and 0<=y<83 for y in x) for i,x in enumerate(b))
def masks(b, passages):
    check_bodies(b)
    out=[set(range(c)) for c in CUT]
    for p in passages:
        i,j,s,t,L=p
        assert 0<=i<j<9 and 0<=s<=s+L<=len(b[i]) and 0<=t<=t+L<=len(b[j])
        out[i].update(range(s,s+L));out[j].update(range(t,t+L))
    return out

def frac(q): return [q.numerator,q.denominator]
def scalar(b, ids, mask):
    h=[]
    for i in ids:
        c=[0]*83
        for k,x in enumerate(b[i]):
            if k not in mask[i]: c[x]+=1
        h.append(c)
    n=sum(map(sum,h)); assert n
    total=[sum(c[a] for c in h) for a in range(83)]
    pear=F(83*sum(x*x for x in total)-n*n,n)
    ns=list(map(sum,h))
    cross=sum((sum(F(c[a]*83-ni,83) for c,ni in zip(h,ns)))**2-sum(F(c[a]*83-ni,83)**2 for c,ni in zip(h,ns)) for a in range(83))*F(83,n)
    independent=83/n*sum((sum(c[a]-ni/83 for c,ni in zip(h,ns)))**2-sum((c[a]-ni/83)**2 for c,ni in zip(h,ns)) for a in range(83))
    assert math.isclose(float(cross),independent,abs_tol=1e-10,rel_tol=1e-12)
    assert math.isclose(float(pear),83*sum((x-n/83)**2 for x in total)/n,abs_tol=1e-10,rel_tol=1e-12)
    return {'N':n,'hist':total,'by_message':h,'flat':frac(pear),'cross':frac(cross)}

def pairs_a(b,ids):
    C=[0]*64; O=[0]*64; runs=[]
    for i,j in itertools.combinations(ids,2):
        x,y=b[i],b[j];d=0
        while d<min(len(x),len(y)) and x[d]==y[d]:d+=1
        if d==0 or d==min(len(x),len(y)):continue
        first=None
        for k in range(1,65):
            valid=d+k<min(len(x),len(y)); hit=valid and x[d+k]==y[d+k]
            if valid: O[k-1]+=1
            if hit:
                C[k-1]+=1
                if first is None:first=k
            elif first is not None:
                runs.append([i,j,d,first,k-1]);first=None
        if first is not None:runs.append([i,j,d,first,64])
    return {'C':C,'O':O,'runs':runs,'S2':sum(C[:32])}

def pairs_b(b,ids):
    C=[0]*64; O=[0]*64; runs=[]
    for i,j in itertools.combinations(ids,2):
        x,y=b[i],b[j]; limit=min(len(x),len(y)); mismatches=[p for p in range(limit) if x[p]!=y[p]]
        if not mismatches or mismatches[0]==0: continue
        d=mismatches[0]; available=min(64,limit-d-1)
        equal=[k for k in range(1,available+1) if x[d+k]==y[d+k]]
        for k in range(available):O[k]+=1
        for k in equal:C[k-1]+=1
        for _,g in itertools.groupby(enumerate(equal),lambda z:z[1]-z[0]):
            v=[z[1] for z in g];runs.append([i,j,d,v[0],v[-1]])
    return {'C':C,'O':O,'runs':runs,'S2':sum(C[:32])}

def compute(b,p):
    mask=masks(b,p); opening=[set(range(x)) for x in CUT];out=[]
    for delete in [-1]+list(range(9)):
        ids=[i for i in range(9) if i!=delete]
        a=pairs_a(b,ids); assert a==pairs_b(b,ids)
        out.append({'selector':'full' if delete<0 else NAMES[delete], 'mask':{str(i):sorted(mask[i]) for i in ids},'b':scalar(b,ids,opening),'bc':scalar(b,ids,mask),'pairs':a})
    return out

def report(rows):
    def val(r,k):
        if k=='S2': return F(r['pairs']['S2'])
        return F(*r['b' if k=='C6' else k]['cross' if k=='C6' else 'flat'])
    rankings={};deltas={}
    for key in ['b','bc','C6','S2']:
        ds=[val(r,key)-val(rows[0],key) for r in rows[1:]]
        deltas[key]=[frac(d) for d in ds]
        rankings[key]=[NAMES[i] for i in sorted(range(9),key=lambda i:-abs(ds[i]))]
    return {'deltas':deltas,'rankings':rankings,'prose':f"Largest absolute b change: {rankings['b'][0]}; largest absolute S2 change: {rankings['S2'][0]}."}

def artifact(b,p):
    rows=compute(b,p); return {'projection':b,'passages':p,'rows':rows,'report':report(rows)}
def verify(a):assert dump(a)==dump(artifact(a['projection'],a['passages']))
def main():
    start=time.monotonic();rng=random.Random(459000000)
    b=[[rng.randrange(83) for _ in range(120)] for _ in range(9)]
    # A shared opening, mismatch, then a planted 13-run and a deliberately concentrated body.
    b[0]=[1,2]+[3]*13+[4]*104+[5]
    b[1]=[1,7]+[3]*13+[8]*104+[9]
    p=[(0,1,30,30,25)]
    a=artifact(json.loads(dump(b)),p);verify(a)
    assert any(r[1]-r[0]+1==13 for r in [(x[3],x[4]) for x in a['rows'][0]['pairs']['runs']])
    assert not any(x[:2]==[0,1] for x in a['rows'][1]['pairs']['runs'])
    assert all(k in a['rows'][1]['mask']['1'] for k in range(30,55))
    assert a['report']['deltas']['b'][0]!=[0,1]
    assert 'E1' in a['report']['prose'] or 'W1' in a['report']['prose']
    for lag in [4,5,8,9,32,33,64]:
        x=[0,1]+[2]*65;y=[0,3]+[4]*65;y[1+lag]=2
        aa=pairs_a([x,y],[0,1]);assert aa==pairs_b([x,y],[0,1]) and aa['C'][lag-1]==1
    assert pairs_a([[1]*80,[1]*80],[0,1])['O']==[0]*64
    assert pairs_a([[0]*80,[1]*80],[0,1])['O']==[0]*64
    for bad in [b[:-1],b+[b[0]]]:
        try:check_bodies(bad);raise RuntimeError('bad size accepted')
        except AssertionError:pass
    for path in [('rows',0,'b','N'),('rows',0,'mask','0'),('rows',0,'pairs','S2'),('report','rankings','b'),('report','prose')]:
        z=json.loads(dump(a)); cursor=z
        for k in path[:-1]:cursor=cursor[k]
        cursor[path[-1]]='corrupted'
        try:verify(z);raise RuntimeError('corruption accepted')
        except AssertionError:pass
    elapsed=time.monotonic()-start
    out={'seed':459000000,'elapsed_seconds':elapsed,'twice_forecast_seconds':2*elapsed,'reserve_seconds':1200,'cap_seconds':10800,'time_arithmetic_only':2*elapsed+1200<10800,'target_preflight_pass':False,'report':a['report'],'artifact_sha256':digest(dump(a)),'controls':'two reducers, lag boundaries, exclusions, fixed partner endpoint, incident deletion, planted run and scalar effect, size and product corruption; incomplete preflight'}
    (ROOT/'generated'/'synthetic.json').write_bytes(dump(a))
    (ROOT/'SYNTHETIC.json').write_bytes(dump(out))
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()

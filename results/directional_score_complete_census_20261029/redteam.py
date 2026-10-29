#!/usr/bin/env python3
"""Independent directional-score primitives and synthetic barrier rehearsal.
Only synthetic fixtures are scored here. No historical score code is imported.
"""
import bisect, collections, json, math, os, statistics, time
from pathlib import Path
from statistics import NormalDist
ROOT=Path(__file__).resolve().parent
SIGNS=(1,-1,1,-1)
def fit(rows):
    if not rows or any(len(r)!=4 or any(not isinstance(x,(int,float)) or not math.isfinite(x) for x in r) for r in rows): raise ValueError('bad training')
    n=len(rows); tables=[]
    for j in range(4):
        c=collections.Counter(r[j] for r in rows); below=0; table=[]
        for x,k in sorted(c.items()):
            table.append((x,(below+k/2)/n)); below+=k
        tables.append(table)
    return n,tables
def fit_sorted(rows):
    n=len(rows); out=[]
    for j in range(4):
        a=sorted(r[j] for r in rows); unique=sorted(set(a))
        out.append([(x,(bisect.bisect_left(a,x)+bisect.bisect_right(a,x))/(2*n)) for x in unique])
    return n,out
def score(model,row):
    if not isinstance(row,(list,tuple)) or len(row)!=4 or any(not isinstance(x,(int,float)) or not math.isfinite(x) for x in row): return None
    n,tables=model; terms=[]
    for x,t,sgn in zip(row,tables,SIGNS):
        if len(t)==1: terms.append(0.); continue
        xs=[v[0] for v in t]; i=bisect.bisect_left(xs,x)
        if i==0: p=t[0][1]
        elif i==len(t): p=t[-1][1]
        else:
            a,b=t[i-1],t[i]; p=a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
        p=max(.5/(n+1),min(1-.5/(n+1),p))
        terms.append(sgn*NormalDist().inv_cdf(p))
    return sum(terms)
def numerator(cal,s):
    if s is None: return None
    if any(x is None or not math.isfinite(x) for x in cal): raise ValueError('bad calibration')
    return 1+sum(x>=s for x in cal)
def export(model,cal,arms):
    result={}
    for name,rows in arms.items():
        records=[]
        for ident,row in rows:
            s=score(model,row); num=numerator(cal,s)
            records.append(dict(id=ident,raw=row,score=s,numerator=num,denominator=len(cal)+1,detected=num is not None and num/(len(cal)+1)<=.01))
        result[name]=records
    return result
def validate(model,cal,arms,out):
    if set(out)!=set(arms): return False
    for arm,rows in arms.items():
        if len(out[arm])!=len(rows): return False
        for (ident,raw),r in zip(rows,out[arm]):
            s=score(model,raw); num=numerator(cal,s)
            if r!=dict(id=ident,raw=raw,score=s,numerator=num,denominator=len(cal)+1,detected=num is not None and num/(len(cal)+1)<=.01): return False
    return True
def finalize(model,cal,arms,path):
    try:
        out=json.loads(Path(path).read_text())
    except (OSError,ValueError): return 'MISSING_OR_CORRUPT'
    if not validate(model,cal,arms,out): return 'DISCREPANCY'
    if any(r['score'] is None for a in out.values() for r in a): return 'INCOMPLETE'
    n={k:sum(r['detected'] for r in v) for k,v in out.items()}
    if set(n)=={'tb3','shift','q4','o3'}:
        return 'PASS' if n['tb3']==0 and n['shift']>=52 and n['q4']>=52 else 'CAPABILITY_STOP'
    return 'COMPLETE'
def write(path,obj): Path(path).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def shift(row,sds): return [row[0]+2*sds[0],max(0,row[1]-2*sds[1]),row[2]+2*sds[2],min(1,max(0,row[3]-2*sds[3]))]
def main():
    start=time.monotonic(); checks={}
    train=[[0,0,4,0],[0,1,4,.5],[2,2,4,1],[4,3,4,1]]; model=fit(train)
    checks['independent_fit']=model==fit_sorted(train)
    checks['midpoints']=model[1][0]==[(0,.25),(2,.625),(4,.875)]
    checks['constant_and_endpoints']=score(model,[-10,0,999,0])==score(model,[0,0,-999,0]) and score(model,[10,0,0,0])==score(model,[4,0,0,0])
    checks['interpolation']=abs(score(model,[1,0,4,0])-(NormalDist().inv_cdf(.4375)-NormalDist().inv_cdf(.125)-NormalDist().inv_cdf(.125)))<1e-12
    checks['invalid']=all(score(model,x) is None for x in ([1,2,3], [1,2,3,None],[1,2,3,float('nan')],[1,2,3,float('inf')]))
    checks['ties']=numerator([0,1,1,2],1)==4
    checks['exact_alpha']=numerator([0]*99,1)==1 and numerator([0]*99,1)/100==.01
    checks['denominator_257']=numerator([1]+[0]*255,1)==2 and numerator([1,1]+[0]*254,1)==3 and 2/257<=.01<3/257
    base=[1,1,4,.5]; s=score(model,base)
    checks['direction']=all(score(model,[base[j]+(0.25 if SIGNS[j]>0 else -0.25) if j==i else base[j] for j in range(4)])>s for i in (0,1,3))
    checks['leakage_guard']=fit(train)==fit([r[:] for r in train]) and fit(train)!=fit(train+[[100,100,100,100]])
    checks['sign_error_detected']=score(model,[4,0,4,0]) != -score(model,[4,0,4,0])
    checks['shift_clipping']=shift([1,.1,2,.1],[2,1,3,1])==[5,0,8,0]
    cal=[0.]*256; arms={'large':[(str(i),[100,-100,4,-100]) for i in range(32)],'same':[(str(i),[0,3,4,1]) for i in range(32)]}
    out=export(model,cal,arms); checks['analytical_controls']=sum(r['detected'] for r in out['large'])==32 and sum(r['detected'] for r in out['same'])==0
    p=ROOT/'generated'/'fixture.json';write(p,out);checks['writer_complete']=finalize(model,cal,arms,p)=='COMPLETE'
    for field,value in [('id','bad'),('raw',[0,0,0,0]),('numerator',999),('denominator',100)]:
        bad=json.loads(p.read_text());bad['large'][0][field]=value;write(ROOT/'generated'/'bad.json',bad);checks['corrupt_'+field]=finalize(model,cal,arms,ROOT/'generated'/'bad.json')=='DISCREPANCY'
    checks['missing']=finalize(model,cal,arms,ROOT/'generated'/'absent.json')=='MISSING_OR_CORRUPT'
    (ROOT/'generated'/'bad.json').write_text('{');checks['corrupt_json']=finalize(model,cal,arms,ROOT/'generated'/'bad.json')=='MISSING_OR_CORRUPT'
    incomplete={'invalid':[('x',[1,2,3])]};write(p,export(model,cal,incomplete));checks['incomplete']=finalize(model,cal,incomplete,p)=='INCOMPLETE'
    passes={'tb3':[(str(i),[0,3,4,1]) for i in range(64)],'shift':[(str(i),[100,-100,4,-100]) for i in range(64)],'q4':[(str(i),[100,-100,4,-100]) for i in range(64)],'o3':[(str(i),[0,3,4,1]) for i in range(64)]}
    write(p,export(model,cal,passes));checks['gate_pass']=finalize(model,cal,passes,p)=='PASS'
    passes['q4']=[(str(i),[0,3,4,1]) for i in range(64)];write(p,export(model,cal,passes));checks['gate_stop']=finalize(model,cal,passes,p)=='CAPABILITY_STOP'
    pilot={'pilot':[(str(i),[100,-100,4,-100]) for i in range(8)]};write(p,export(model,cal,pilot));checks['eight_writer']=finalize(model,cal,pilot,p)=='COMPLETE'
    receipt={'checks':checks,'all_pass':all(checks.values()),'seconds':time.monotonic()-start,'scope':'synthetic fixtures only; historical identities not supplied'};write(ROOT/'PREPARATION.json',receipt);print(json.dumps(receipt,indent=2))
if __name__=='__main__': main()

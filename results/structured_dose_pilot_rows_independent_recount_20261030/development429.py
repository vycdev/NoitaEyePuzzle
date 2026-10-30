#!/usr/bin/env python3
import copy,json,random,hashlib
import recount429 as r
random.seed(429000000)
def edge(i,j,a,b,n,S):
    pairs=list(zip(S[i][a:a+n],S[j][b:b+n]))
    return dict(i=i,j=j,start=a,end=a+n,other_start=b,other_end=b+n,offset=b-a,length=n,arrows=[list(x) for x in sorted(set(pairs))])
def rejects(fn):
    try:fn()
    except (AssertionError,KeyError,ValueError):return
    raise AssertionError('fault not rejected')
def run():
    # Exact lags around each requested bin boundary, and zero/identical/truncated bodies.
    for lag in (8,9,32,33):
        a=list(range(80));b=[0,99]+list(range(100,178));b[1+lag]=a[1+lag]
        h,o=r.lag_a([a,b]);assert r.lag_b([a,b])==(h,o) and h[lag-1]==1 and sum(h)==1
    for s in (([1,2],[3,2]),([1,2],[1,2]),([1,2],[1,2,3]),([1,2],[1,3])):
        h,o=r.lag_a(s);assert r.lag_b(s)==(h,o) and sum(h)==0
    # Distinct labels rather than length; physical shifted triangles.
    for n in (24,25,26):
        S=[list(range(40)),[99]+list(range(39)),[98,99]+list(range(38))]
        H=[edge(0,1,0,1,n,S),edge(1,2,1,2,n,S),edge(0,2,0,2,n,S)]
        v=r.structure(S,H);assert v['triangle_agreements']==n and v['triangle_failures']==0 and v['closures']==1 and v['closure_status']=='EXACT'
    S=[[i%4 for i in range(30)] for _ in range(3)];H=[edge(0,1,0,0,30,S),edge(1,2,0,0,30,S),edge(0,2,0,0,30,S)]
    assert r.structure(S,H)['triangle_agreements']==4
    assert r.structure([list(range(10)) for _ in range(3)],[])['triangle_agreements']==0
    assert r.structure(S,H,cap=0)['closure_status']=='UNKNOWN'
    # Two full partial maps, a three-cycle and transposition, disagree both directions.
    S=[[0,1,2],[1,2,0],[1,0,2]]
    H=[edge(0,1,0,0,3,S),edge(0,2,0,0,3,S)]
    assert r.structure(S,H)['noncommuting']==3
    assert r.structure(S,list(reversed(H)))['noncommuting']==3
    # 69 observed paths certifies a lower bound, not an exact count.
    S=[list(range(30)) for _ in range(9)];H=[edge(i,j,0,0,30,S) for i in range(9) for j in range(i+1,9)]
    assert r.structure(S,H)['closure_status']=='AT_LEAST'
    # Abstract finalizer fixture: impossible with a physically consistent overlap.
    # Verify global conflict veto is represented by projection comparison.
    base=r.structure(S,[]);fake=copy.deepcopy(base);fake.update(triangle_agreements=26,triangle_failures=1);r.finalize(fake)
    assert not fake['hits']['triangle_agreements'] and not fake['joint']
    # All 24 rows, matched strata and serialized actual measurement/report.
    arms=['K0']+[f'OR{i}' for i in range(5)]+[f'AP{i}' for i in range(5)]+['R8']
    records=[]
    for arm in arms:
        for control in (False,True):
            for lang in ('en','fi'):
                for trial in range(4):
                    records.append(dict(id=arm+('_NULL' if control else ''),control=control,language=lang,trial=429000000+trial,S=[[1,2,3],[1,4,3]],H=[]))
    records=json.loads(json.dumps(records));r.validate(records)
    for x in records:x['measurement']=r.measure(x)
    text=r.prose(r.summarize(records));assert 'K0:' in text
    broken=copy.deepcopy(records);broken.pop();rejects(lambda:r.validate(broken))
    broken=copy.deepcopy(records);broken[0]=copy.deepcopy(broken[1]);rejects(lambda:r.validate(broken))
    broken=copy.deepcopy(records);broken[0]['language']='EN';rejects(lambda:r.validate(broken))
    changed=copy.deepcopy(records);changed[0]['S'][1][2]=7;changed[0]['measurement']=r.measure(changed[0]);assert r.prose(r.summarize(changed))!=text
    crossing=copy.deepcopy(records)
    for x in crossing[:4]:
        x['measurement']['triangle_agreements']=26; r.finalize(x['measurement'])
    assert r.prose(r.summarize(crossing))!=text
    cov,diff=r.projection_compare(records[0]['measurement'],{'S2':999});assert cov==['S2'] and diff==['S2']
    # Serialized producer-projection faults are rejected even when their own envelope is rehashed.
    for field,value in [('S2',999),('triangle_agreements',999),('closure_status','UNKNOWN')]:
        proj=copy.deepcopy(records[0]['measurement']);proj[field]=value
        payload=json.dumps(proj,sort_keys=True); envelope={'payload':payload,'sha256':hashlib.sha256(payload.encode()).hexdigest()}
        assert hashlib.sha256(envelope['payload'].encode()).hexdigest()==envelope['sha256']
        assert r.projection_compare(records[0]['measurement'],json.loads(envelope['payload']))[1]
    # Empty owned rebuild uses only serialized export and deterministically reproduces the report.
    export=json.loads(json.dumps([{k:v for k,v in x.items() if k!='measurement'} for x in records]))
    r.validate(export)
    for x in export:x['measurement']=r.measure(x)
    assert r.prose(r.summarize(export))==text
    altered=copy.deepcopy(H[0]);altered['arrows'][0][1]=999
    rejects(lambda:r.structure(S,[altered]))
    return {'status':'PASS','lag_boundaries':[8,9,32,33], 'triangle_support':[24,25,26], 'rows':24,'records':len(records),'closure_status':['EXACT','AT_LEAST','UNKNOWN'],'note':'Abstract global-conflict finalizer fixture; no claim of physical realizability.'}
if __name__=='__main__':print(json.dumps(run(),indent=2))

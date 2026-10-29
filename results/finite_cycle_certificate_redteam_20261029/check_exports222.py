#!/usr/bin/env python3
import json, pathlib, hashlib, sys, time, collections, copy
import audit222 as a
BASE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/coset_finite_cycle_certificates_20261029')
OUT=pathlib.Path('results/finite_cycle_certificate_redteam_20261029/generated')
def maps_in(raw):return [{int(x):int(z) for x,z in m.items()} for m in raw]
def check(m,n,r):
    edges=r['edges']; expected=[]
    for i,mi in enumerate(m):
        for j,mj in enumerate(m):
            if i==j:continue
            for y,z in mj.items():
                for x,w in mi.items():
                    if z==w: expected.append((y,x,a.K[j]-a.K[i],i,j,z))
    assert collections.Counter(map(tuple,edges))==collections.Counter(expected), 'edge provenance or completeness'
    independent=a.modular(m,n); reference={frozenset(s):ds for s,ds in independent}
    assert len(r['components'])==len(reference)
    visited=set(); elimcount=0
    for c in r['components']:
        p={int(x):v for x,v in c['potentials'].items()}; sites=frozenset(p); assert sites in reference and not (sites&visited);visited.update(sites)
        root=c['root'];assert root in p and p[root]==0 and set(map(int,c['paths']))==set(p)
        for end,path in c['paths'].items():
            current=root; total=0
            for ix,sign in path:
                assert sign in (-1,1) and 0<=ix<len(edges)
                u,v,t,i,j,z=edges[ix]
                if sign==-1:u,v,t=v,u,-t
                assert current==u and u in sites and v in sites
                current=v;total+=t
            assert current==int(end) and total==p[int(end)]
        ds=reference[sites]; assert c['admissible']==ds
        eliminations=c['eliminations'];assert set(map(int,eliminations))==set(range(1,n+1))-set(ds)
        for dsval,w in eliminations.items():
            d=int(dsval); typ=w['kind']
            if typ=='edge':
                ix=w['edge'];assert 0<=ix<len(edges);u,v,t,*_=edges[ix];assert u in sites and v in sites and (p[u]+t-p[v])%d
            elif typ=='sites':
                x,y=w['x'],w['y'];assert x in sites and y in sites and x!=y and (p[x]-p[y])%d==0
            elif typ=='outputs':
                i,x,z=w['a'];j,y,q=w['b'];assert x in sites and y in sites and m[i].get(x)==z and m[j].get(y)==q
                assert (z==q)!=((p[x]+a.K[i]-p[y]-a.K[j])%d==0)
            else:raise AssertionError('unknown witness')
            elimcount+=1
    general=any(not ds for ds in reference.values());cycle=any(n not in ds for ds in reference.values())
    assert (r['general_reject'],r['cycle_reject'])==(general,cycle)
    return {'components':len(reference),'eliminations':elimcount,'general_reject':general,'cycle_reject':cycle}
def run():
    manifest=json.loads((BASE/'MANIFEST.json').read_text());seal=json.loads((BASE/'SEAL.json').read_text()); rows=[];start=time.monotonic()
    for filename in ('pilot.json','main.json'):
        name='generated/'+filename; p=BASE/name; data=p.read_bytes();digest=hashlib.sha256(data).hexdigest(); rec=manifest['ignored_bulk'][name]
        assert digest==rec['sha256']==seal['bulk'][filename] and len(data)==rec['bytes']
        for row in json.loads(data):
            m=maps_in(row['maps']);n=3 if row['kind']=='constructed' else 83
            try: result=check(m,n,row['result']);result.update({'file':filename,'kind':row['kind'],'case':row['case'],'ok':True});rows.append(result)
            except Exception as e:
                rows.append({'file':filename,'kind':row['kind'],'case':row['case'],'ok':False,'error':repr(e)}); raise
    (OUT/'comparisons.json').write_text(json.dumps(rows,indent=2)+'\n')
    summary={}
    for row in rows:
        key=row['file']+'/'+row['kind']; item=summary.setdefault(key,{'cases':0,'general_reject':0,'cycle_reject':0,'components':0,'eliminations':0})
        for field in item:item[field]+=1 if field=='cases' else row[field]
    print(json.dumps({'summary':summary,'seconds':time.monotonic()-start},indent=2))
if __name__=='__main__':run()

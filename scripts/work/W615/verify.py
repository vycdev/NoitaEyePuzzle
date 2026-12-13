"""Cross-check compact W615 receipts, including independent omission decisions."""
import json, time, itertools
from collections import Counter
import crib as c
from strict import independent
from replay import controls,raw


def load(name):
    return json.loads((c.OUT/(name+'.json')).read_text())


start=time.monotonic()
k=load('crib')
assert k['obs']==[0,0,11] and k['plants']==[24,24]
assert sum(sum(g['freq'].values()) for g in k['groups'].values())==1932
for arm in ['N','text']:
    assert sum(k[arm]['freq'].values())==999
    assert k[arm]['tails'][:2]==[1,1]
    d=load('threshold_'+arm)
    assert len(set(d['hits']))==len(d['hits'])
    assert d['p']==(len(d['hits'])+1)/1000
assert load('threshold_audit')==dict(actual=3888,tiny=150,null=3240,
                                     seconds=load('threshold_audit')['seconds'])
a,b=load('omit'),load('omit_check')
for key,v in b.items():
    if key=='seconds':continue
    assert all(a[key][k0]==val for k0,val in v.items())
p=load('restore')
for k in ['E1W2','E4E3']:
    z=load('spacers')[k]
    assert p[k]['counts']==z['counts']
    assert [s[0] for s in p[k]['breaks'] if len(s)==1]==z['single']
assert set(load('defect_index')['hits'])==set(load('defect_tuple')['hits'])
rows,a,bs=controls(0,'E',raw())
out=Counter()
for key,w in load('defect_tuple')['hits'].items():
    pair,mode,i,j=key.split('_')
    u,v=pair[:2],pair[2:]
    t=''.join(z for k,z in enumerate(a+bs[int(mode)]) if k not in (int(i),int(j)))
    y=rows[u]+rows[v]
    if w:
        assert sorted(set(w))==w and len(t)==len(w)
        assert c.conflict(t,[y[k] for k in w])[0]==len(w)
    else:
        assert not independent(t,y)
    out[(1 if i==j else 2,'strict' if w else 'weak only')]+=1
print('Omissions',out)
print('Verified in',time.monotonic()-start,'seconds')
files=list(c.OUT.iterdir())
sizes=[f.stat().st_size for f in files]
assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
print(len(files),'receipts,',sum(sizes),'bytes')
audit=load('dropnull_audit')
assert set(audit['actual'])=={k for k,w in load('defect_tuple')['hits'].items() if w}
for arm in ('N','text'):
    r=load('dropnull_'+arm)
    assert r['hits']==sorted(set(r['hits'])) and max(r['hits'])<=r['trials']<=999
    assert (len(r['hits'])+1)/1000==r['lower']
    assert r['steps']>=(r['trials']-len(r['hits']))*195048+len(r['hits'])
    print(arm,'hits',len(r['hits']),'packets',r['trials'],'lower',r['lower'])

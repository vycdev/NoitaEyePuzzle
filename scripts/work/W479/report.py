"""Reconstruct held-panel contributions, adjusted p-values and fold diagnostics."""
from screen import *
from cv import pools

def panels():
    d=np.load(TMP/'eye-0.npz')
    h=d['h'][0]
    z=d['z'][0]
    rows=[]
    for j in range(6,9):
        x=[int(a) if a>=0 and h[a]>=0 else -1 for a in z[j]]
        edges=[(u,v) for u,v in zip(x,x[1:]) if min(u,v)>=0]
        same=sum(h[u]==h[v] for u,v in edges)
        a=[h[v] for v in x if v>=0]
        m=[a.count(k) for k in sorted(set(a))]
        e=len(edges)*sum(b*(b-1) for b in m)/(len(a)*(len(a)-1))
        within=[];between=[]
        for u in range(K):
            for v in range(u):
                if min(h[u],h[v])>=0:
                    (within if h[u]==h[v] else between).append(abs(x.count(u)-x.count(v)))
        rows.append(dict(panel=names[j],n=len(a),m=m,edges=len(edges),same=int(same),expected=e,
                       within=[sum(within),len(within)],between=[sum(between),len(between)],
                       count=float(np.mean(between)-np.mean(within))))
    a=sum(r['same']-r['expected'] for r in rows)/sum(r['edges'] for r in rows)
    b=np.mean([r['count'] for r in rows])
    assert np.allclose([a,b],d['s'][0],atol=1e-14)
    return rows

def tilt_summary():
    rows=[json.loads((OUT/f'tilt{i}.json').read_text()) for i in range(6)]
    v=sorted(rows[1:],key=lambda r:r['p'])
    q=0
    for i,r in enumerate(v):
        q=max(q,min(1,r['p']*(5-i)))
        r['holm']=q
    return rows

def folds():
    x=np.load(TMP/'cv-eye-0.npz')['out'][0,:,0,:]
    return [dict(panel=name,edges=int(e),adjacency=a/e,count=b) for name,(a,e,b) in zip(names,x)]

if __name__=='__main__':
    data=dict(held=panels(),folds=folds(),tilt=tilt_summary())
    print(data['held'])
    for row in data['folds']:print(row)
    for r in data['tilt']:print(r['arm'],r['same'][2],r['s'][2],r['hits'],r['lower'],r.get('holm'),r['seconds'],r['attempts'][-1])
    (OUT/'details.json').write_text(json.dumps({k:v for k,v in data.items() if k!='tilt'}|{'holm':[r.get('holm') for r in data['tilt']]})+'\n')

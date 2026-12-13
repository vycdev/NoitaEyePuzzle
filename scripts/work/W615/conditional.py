"""Follow-up G, header and core masks are in body coordinates."""
import json,itertools,time
from collections import Counter
import crib as c
from replay import controls,raw,prev,length,placements
from short import disjoint


def masks(rows):
    atlas=json.load(open('results/eye_passage_context_atlas_20261029/ATLAS.json'))
    assert len(atlas['rows'])==18
    keep={k:set() for k in rows}
    for leg in atlas['rows']:
        for k,(i,j) in zip(leg['bodies'],leg['coordinates']):
            keep[k].update(range(i-1,j-1))
    assert {k:len(v) for k,v in keep.items()}==atlas['overlap']['unique_endpoint_coverage']
    for k in rows: keep[k].update(range(23))
    fix={k:set() for k in rows}
    data=json.loads((c.OUT/'crib.json').read_text())
    for k,i,*_ in data['groups']['same_forward']['ties']:
        fix[k].update(range(i,i+11))
    return dict(M=keep,anchored=fix)


def draw(rows,arm,i,keep):
    r=c.rng(arm,i)
    packet={}
    for k,x in rows.items():
        free=[j for j in range(len(x)) if j not in keep[k]]
        y=x[:]
        while True:
            z=[x[j] for j in free]
            r.shuffle(z)
            for j,v in zip(free,z): y[j]=v
            if all(a!=b for a,b in zip([66]+y,y)): break
        assert sorted(x)==sorted(y) and all(y[j]==x[j] for j in keep[k])
        packet[k]=y
    return packet


def attrition(rows,keep):
    short=json.loads((c.OUT/'short.json').read_text())
    hits=short['Falseforward']['strict']
    out={}
    def classify(u,v):
        if max(u[2],v[2])<=23: return 'opening'
        if all(not keep[k].intersection(range(i,j)) for k,i,j,g in (u,v)): return 'free'
        return 'other'
    out['origin']=Counter(classify(u,v) for u,v in hits)
    for n in range(1,6):
        count=Counter()
        good=[]
        a='WHATIS'+'ABOVE'[:n]
        b='WHATIS'+'BELOW'[:n]
        for (u,i,j,g),(v,k,l,h) in hits:
            for d,e in itertools.product(range(2),repeat=2):
                U=(u,i,j+d+n,g+[d])
                V=(v,k,l+e+n,h+[e])
                if j+d+n>len(rows[u]) or l+e+n>len(rows[v]):
                    count['end']+=1
                    continue
                if not disjoint(U,V):
                    count['overlap']+=1
                    continue
                x=rows[u][i:i+4]+rows[u][j-2:j]+rows[u][j+d:j+d+n]
                y=rows[v][k:k+4]+rows[v][l-2:l]+rows[v][l+e:l+e+n]
                ok=c.code(a+b)==c.code(x+y)
                assert ok==(c.conflict(a+b,x+y)[0]==len(a+b))
                if ok:
                    good.append([U,V])
                    count['ok']+=1
                elif c.code(a)!=c.code(x) or c.code(b)!=c.code(y): count['within']+=1
                else: count['cross']+=1
        out[n]=dict(count=count,good=good)
    return out


if __name__=='__main__':
    start=time.monotonic()
    rows,a,bs=controls(0,'E',raw())
    keep=masks(rows)
    out=attrition(rows,keep['M'])
    print(out['origin'],[out[n]['count'] for n in range(1,6)],flush=True)
    t=[prev(a+b) for b in bs]
    for arm,m in keep.items():
        freq=Counter()
        for i in range(1,1000):
            x=draw(rows,arm,i,m)
            best=hits=0
            for *_,d,p in placements(x):
                z=length(t[0],d,p)
                if z<11: continue
                for code in t:
                    n=length(code,d,p)
                    best=max(best,n-11)
                    hits+=n==43
            if i<=24:
                assert (hits,best)==c.scan(list(x.values()),c.texts())[0][:2]
            freq[str((hits,best))]+=1
        out[arm]=dict(freq=freq,fixed={k:len(v) for k,v in m.items()})
        print(arm,out[arm],flush=True)
    out['seconds']=time.monotonic()-start
    (c.OUT/'conditional.json').write_text(json.dumps(out,indent=1)+'\n')

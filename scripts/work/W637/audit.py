"""Small independent checks on the certificates and the conditioned null design."""
from replay import *
import sys
sys.path.insert(0,'scripts')
from work.W536.screen import load

def get(name):
    return json.loads((OUT/(name+'.json')).read_text())

def cert(w,rows):
    a,b=w
    t,u=[tokens(v,1) for v in w]
    A,B=[windows(rows,len(z)) for z in [t,u]]
    domains=[[j for j,v in enumerate(side) for _ in v] for side in w]
    e=[(i,j) for i,x in enumerate(t) for j,y in enumerate(u)
       if x==y and not (12<=i<18) and j>=6]
    def support(edges):
        totals=Counter();by=Counter()
        for p,_,x in A:
            letters=tuple(x[i] for i,j in edges)
            totals[letters]+=1;by[p,letters]+=1
        z=0
        for q,_,y in B:
            k=tuple(y[j] for i,j in edges)
            z+=totals[k]-by[q,k]
        return z
    out=[]
    for n in (1,2):
        counts=[support(es) for es in it.combinations(e,n)
                if len({t[i][0][0] for i,j in es})==n
                and all(len({domains[h][pair[h]] for pair in es})==n for h in range(2))]
        out.append(dict(candidates=len(counts),minimum=min(counts)))
    test=get('replay')['certificate']
    assert len(e)==test['edges'] and out==test['tried'][:2]
    es=test['witness'];assert all(tuple(pair) in e for pair in es)
    assert [support(es[:n]) for n in (1,2,3)]==test['track']
    assert [support(es[:j]+es[j+1:]) for j in range(3)]==test['proper']
    true={v:k for k,v in enumerate(dict.fromkeys(t+u))}
    for i,j in e:assert true[t[i]]==true[u[j]]
    return out

def run():
    start=time.monotonic()
    w=source();rows=read()
    assert w==get('screen')['words']
    ab=cert(w,rows)
    rec=[]
    for m in range(2):
        for i,k in enumerate(['A','B']):
            s=tokens(w[i],m)
            d=get('screen')['modes'][m][k]
            assert d['full']==0
            j=d['best'];where=[]
            for p,l,x in windows(rows,len(s)):
                if prefix(s,x)!=j:continue
                h=next(h for h in range(j) if (s[h]==s[j])!=(x[h]==x[j]))
                where.append([p,l,h,j,x[h],x[j]])
            assert where[0][:2]==d['first'][0] and len(where)==d['ties']
            rec.append(where)
    # Independent raw value anchor census and checks on the conditioned mask.
    X=windows(rows,6)
    anchors=[];weak=[]
    for p,i,x in X:
        for q,j,y in X:
            if p==q or x[:4]!=y[:4]:continue
            if x[1]==x[4] and x[5]==y[5]:weak.append([p,i,q,j,x,y])
            label='SILMINSILMÄN'
            if all(len({label[k] for k,h in enumerate(x+y) if h==v})==1 for v in set(x+y)):
                anchors.append([p,i,q,j])
    assert len(weak)==2 and len(anchors)==30
    body,holes,chart=load()
    for p,i,q,j in anchors:
        for h,l in [(p,i),(q,j)]:holes[names.index(h)].update(range(l+1,l+7))
    free=[[j-1 for j in range(len(row)) if j not in mask] for row,mask in zip(body,holes)]
    from condition import fixed
    assert fixed([(names.index(p),names.index(q),i,j) for p,i,q,j in anchors],
                 [row[1:] for row in body])==free
    d=dict(seconds=time.monotonic()-start,shorter=ab,prefixes=rec,equality_only=weak,
           anchors=anchors,free=list(map(len,free)))
    print(d['seconds'],d['free'],[a[0] for a in rec])
    (OUT/'audit.json').write_text(json.dumps(d,indent=1)+'\n')

if __name__=='__main__':run()

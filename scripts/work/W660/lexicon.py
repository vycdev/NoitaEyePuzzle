"""Audit whether unconstrained replacement intervals accept K vocabulary."""
from source import *
from replay import merge,flag

def candidate(w,p,q,i,s,t,x,vocab):
    r=x[i];z=w[len(w)-q:]
    keep=[]
    if p*q:
        sizes=[t-s-p-q]
    else:
        sizes=range(1,min(max(vocab),len(r)-t if p else s)+1)
    for n in sizes:
        if n not in vocab:continue
        pos=s if p else s-n
        g=r[pos:pos+p+n+q]
        key=code(g)
        for word in vocab[n]:
            a=flags([w[:p],word,z])
            assert flag([w[:p],word,z])==a
            ok=code(a)==key
            assert ok==(pair(a,g)[0]==len(a))
            if ok:keep.append((a,g,word,pos))
    return keep

def join(left,right):
    out=[]
    for a,u,w,s in left:
        for b,v,y,t in right:
            if w==y:continue
            ok=code(a+b)==code(u+v)
            assert ok==merge(a,u,b,v)==(pair(a+b,u+v)[0]==len(a+b))
            if ok:out.append((w,y,s,t))
    return out

def tests():
    for k in range(1,25):
        r=rng('lexicon',k)
        w='SANAUUSIPAIKKA'
        p,q=[(4,6),(0,6),(4,0)][k%3]
        vocab={3:['HÄN','HÄT']}
        a,b=[flags([w[:p],v,w[len(w)-q:]]) for v in vocab[3]]
        d=dict(zip(sorted(set(a+b)),r.sample(range(82),len(set(a+b)))))
        x=[bytes(map(d.get,s)) for s in (a,b)]
        def hits():
            return join(*(candidate(w,p,q,i,0 if p else 3,len(t) if q else p,x,vocab) for i,t in enumerate(x)))
        assert ('HÄN','HÄT',0,0) in hits()
        x[1]=bytes(82 if z==d['H'] else z for z in x[1])
        assert not hits()

def run():
    t0=time.perf_counter()
    tests()
    _,_,d,_=roster()
    x=physical()[0]
    vocab=defaultdict(list)
    for word in sorted({v for _,line in d.values() for v in line}):vocab[len(word)].append(word)
    locs=sorted(set(tuple(v) for v in json.loads((OUT/'wildcheck.json').read_text())['coords']))
    out={};counts=defaultdict(Counter);examples=[]
    for row in locs:
        i,p,q,whole,a,s,t,b,u,v=row
        w=''.join(d[i][1])
        left=candidate(w,p,q,a,s,t,x,vocab)
        right=candidate(w,p,q,b,u,v,x,vocab)
        hits=join(left,right)
        for tag,test in [('whole',whole),('late',min(s,u)>=23)]:
            if test:
                h=counts[tag];h['distinct']+=1
                h['both_nonempty']+=not (p*q and (t-s==p+q or v-u==p+q))
                h['left']+=bool(left);h['right']+=bool(right)
                h['local']+=bool(left and right)
                h['joint']+=bool(hits);h['count']+=len(hits)
        examples.append([row,len(left),len(right),len(hits),hits[:1]])
    print(counts,sum(map(len,vocab.values())),examples[:2])
    save('lexicon',dict(counts=counts,examples=examples,vocabulary=sum(map(len,vocab.values())),seconds=time.perf_counter()-t0))
if __name__=='__main__':run()

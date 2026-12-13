import json,time,sys,hashlib
from collections import Counter
from common import t,lit,OUT,TMP,CELLS

def source(data,side,tag,i,tokenkey=None):
    g=t.rng(tag+'-'+side,i)
    start=(16 if tokenkey is None else 0)+(17 if side in 'BE' else 0)
    out=[]
    for n,k in zip(t.L,g.sample(range(start,start+17),9)):
        row=data[0][k]
        if tokenkey is None:
            pos=g.randrange(len(row)-n+2)
            out.append(row[pos:pos+n-1])
        else:
            pos=g.choice([j for j in data[2][k,n-1] if row[j]!=tokenkey[66]])
            out.append([66]+[tokenkey.index(x) for x in row[pos:pos+n-1]])
            assert all(a!=b for a,b in zip(out[-1],out[-1][1:]))
    return out

def packets(book,dct,tag,i):
    g,key=t.pools(book[1],tag+'-key',i)
    h,other=t.pools(book[1],tag+'-new',i)
    a,b=[source(book,z,tag,i) for z in 'AB']
    tokenkey=t.rng(tag+'-tokens',i).sample(dct[1],83)
    wires=[t.verse.encode(src,p,k,t.rng(tag+'-emit'+z,i),tag.endswith('cycle'))
           for z,src,p,k in [('A',a,g,key),('B',b,g,key),('C',b,h,other)]]
    wires.extend(source(dct,z,tag,i,tokenkey) for z in 'DE')
    return key,wires

def vector(y,tag,i):
    v=t.table(y,tag,i)
    assert t.direct(y)==v[0]
    c=Counter(m[j] for m,f in zip(y,t.F) for j in f)
    return [c[j] for j in t.K], t.residual(v)

def match(key,c,r,top=34):
    flag=t.aliases(key)
    counts=[sorted((c[a],c[b])) for a,b in t.PAIRS]
    remaining=[q for q in range(t.D) if not flag[q]]
    out=[]
    for p in t.select(r,top):
        if not flag[p]: continue
        x,y=counts[p]
        q=min(remaining,key=lambda j:(abs(counts[j][0]-x)+abs(counts[j][1]-y),abs(r[p]-r[j]),j))
        remaining.remove(q)
        out.append([p,q])
    return out

def row(key,vectors):
    ans={}
    for train,held in [('A','BC'),('D','E')]:
        c,r=vectors[train]
        matches=match(key,c,r)
        obs=[]
        for p,q in matches:
            x,y=t.PAIRS[p]
            u,v=t.PAIRS[q]
            obs.append([p,q,key[x],''.join(sorted((key[u],key[v]))),
                        *sorted([c[x],c[y]]),*sorted([c[u],c[v]]),r[p],r[q],
                        *[vectors[h][1][j] for h in held for j in (p,q)]])
        ans[train]=obs
    return ans

def run(tag,book,dct):
    tic=time.monotonic()
    out=[]
    with (TMP/(tag+'.jsonl')).open('w') as f:
        for i in range(64):
            key,w=packets(book,dct,tag,i)
            vec={z:vector(y,tag+'-M'+z,i) for z,y in zip('ABCDE',w)}
            data=row(key,vec)
            data['digest']=hashlib.sha256(b''.join(bytes(m) for y in w for m in y)).hexdigest()
            out.append(data)
            print(json.dumps([''.join(key[j] for j in t.K),vec],separators=(',',':')),file=f,flush=True)
    secs=time.monotonic()-tic
    (OUT/(tag+'.json')).write_text(json.dumps(dict(seconds=secs,rows=out),separators=(',',':'))+'\n')
    print(tag,secs,flush=True)

if __name__=='__main__':
    for lang in sys.argv[1:]:
        book=t.verse.book(lang)
        dct=lit.dictionary(lang)
        for tag in CELLS:
            if tag.startswith(lang): run(tag,book,dct)

"""Larger independent replication, including symmetric selection."""
from common import OUT,TMP,t,lit,CELLS
from main import packets,vector,match
from check import replay_matches,rebuild,w
from stats635 import sign,holm,describe
from balance import analyze
from itertools import combinations
import hashlib,json,time,sys

def blind(key,c,r):
    edges=[]
    for p,q in combinations(sorted(t.select(r)),2):
        a,b=sorted(c[j] for j in t.PAIRS[p])
        x,y=sorted(c[j] for j in t.PAIRS[q])
        dist=abs(a-x)+abs(b-y)
        gap=abs(r[p]-r[q])
        if dist<=2 and gap*4<=199: edges.append((dist,gap,p,q))
    edges.sort()
    seen=set()
    pairs=[]
    for _,_,p,q in edges:
        if p in seen or q in seen: continue
        seen.update((p,q))
        pairs.append((p,q))
    flags=t.aliases(key)
    return [[p,q] if flags[p] else [q,p] for p,q in pairs if flags[p]!=flags[q]]

def verify_blind(key,c,r):
    # Repeatedly search remaining candidates for the lowest feasible cost.
    order=sorted(range(len(r)),key=lambda a:(-r[a],a))[:34]
    pool={p:sorted(map(c.__getitem__,t.PAIRS[p])) for p in order}
    out=[]
    while len(pool)>1:
        best=None
        for p,(x,y) in pool.items():
            for q,(u,v) in pool.items():
                if p>=q or abs(r[p]-r[q])>49: continue
                d=abs(x-u)+abs(y-v)
                z=(d,abs(r[q]-r[p]),p,q)
                if d<=2 and (best is None or z<best): best=z
        if best is None: break
        _,_,p,q=best
        del pool[p],pool[q]
        pair=sorted([p,q],key=lambda j:len(set(map(key.__getitem__,t.PAIRS[j]))))
        a,b=pair
        if len(set(map(key.__getitem__,t.PAIRS[a])))==1 and len(set(map(key.__getitem__,t.PAIRS[b])))==2:
            out.append(pair)
    return out

def event(key,vec,z,held,p,q):
    c,r=vec[z]
    a,b=t.PAIRS[p]
    u,v=t.PAIRS[q]
    assert key[a]==key[b] and key[u]!=key[v]
    return [p,q,key[a],''.join(sorted(key[u]+key[v])),*sorted([c[a],c[b]]),*sorted([c[u],c[v]]),
            r[p],r[q],*[vec[h][1][j] for h in held for j in (p,q)]]

def generate(tag,book,dct):
    tic=time.monotonic()
    data={s:[] for s in ('original','blind')}
    # Reparse and reconstruct all alias encodings independently.
    books=w.corpus(tag[6:8]),dct
    with (TMP/(tag+'.jsonl')).open('w') as f:
        for i in range(256):
            key,wire=packets(book,dct,tag,i)
            s,raw=rebuild(tag,i,books)
            assert all(key[j]==s[j] for j in t.K)
            assert [b''.join(map(bytes,y)) for y in wire]==raw
            vec={z:vector(y,tag+'-M'+z,i) for z,y in zip('ABCDE',wire)}
            print(json.dumps([s,vec],separators=(',',':')),file=f)
            for name in data:
                row={}
                for z,held in [('A','BC'),('D','E')]:
                    args=(key,*vec[z])
                    if name=='original':
                        picks=match(*args)
                        assert list(map(tuple,picks))==replay_matches(*args)
                    else:
                        picks=blind(*args)
                        assert picks==verify_blind(*args)
                    row[z]=[event(key,vec,z,held,p,q) for p,q in picks]
                    for j,h in enumerate(held):
                        scores=vec[h][1]
                        assert sum(scores[p] for p,q in picks)-sum(scores[q] for p,q in picks)==sum(
                            v[10+2*j]-v[11+2*j] for v in row[z])
                data[name].append(row)
            if i%64==63: print(tag,i+1,time.monotonic()-tic,flush=True)
    (OUT/(tag+'.json')).write_text(json.dumps(dict(seconds=time.monotonic()-tic,data=data),separators=(',',':'))+'\n')

def report():
    tic=time.monotonic()
    tests={}
    for tag in CELLS:
        data=json.loads((OUT/('fresh-'+tag+'.json')).read_text())['data']
        for name,rows in data.items():
            assert len(rows)==256
            for z,h,j in [('A','B',10),('A','C',12),('D','E',10)]:
                k='fresh-'+name+'-'+tag+'-'+h
                m=[v[z] for v in rows]
                tests[k]={**sign(k,[[x[j]-x[j+1] for x in a] for a in m]),**describe(tag,m,j),
                          'choices':analyze(tag,rows,z,j)['all']}
    holm(tests)
    for k,v in sorted(tests.items()):
        print(k,v['held']['n'],v['empty'],v['keys'],*[round(v[q],5) for q in ('delta','p','holm','countL1','trainGap','trainAbs')],
              *[round(v['choices'][a]['choice'],4) for a in ('train','held')])
    (OUT/'fresh-summary.json').write_text(json.dumps(dict(seconds=time.monotonic()-tic,tests=tests),indent=1)+'\n')

if __name__=='__main__':
    for lang in sys.argv[1:]:
        book=t.verse.book(lang)
        dct=lit.dictionary(lang)
        for tag in CELLS:
            if tag.startswith(lang): generate('fresh-'+tag,book,dct)
    if len(sys.argv)==1: report()

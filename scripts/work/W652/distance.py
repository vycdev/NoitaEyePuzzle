from bound import *

def readpairs(text):
    lines=iter(text.splitlines());out={}
    for s in lines:
        *key,n=map(int,s.split())
        out[tuple(key)]={tuple(map(int,next(lines).split())) for _ in range(n)}
    return out

def cheap():
    r=json.loads((O/'bound.json').read_text())
    ok=set(tuple(a[:4]) for a in r['pairs'])
    def needed(v):
        return [(a,b,v[a],v[b]) for a,b in it.combinations(range(9),2) if max(v[a],v[b])<2]
    targets=[v for v in it.product(range(3),repeat=9) if sum(v)==15 and set(needed(v))<=ok]
    edges=readpairs((D/'pair_hits.txt').read_text())
    missing=sorted(set(e for t in targets for e in needed(t))-edges.keys())
    data=''.join(' '.join(map(str,e))+'\n' for e in missing)
    text=subprocess.check_output([str(D/'cross'),*[str(D/(k+'.pool')) for k in names],'enumerate'],input=data,text=True)
    edges.update(readpairs(text))
    pool=[(D/(k+'.pool')).read_text().splitlines()[1:] for k in names]
    xs=paths()
    anchors=[];counts=[]
    for v in targets:
        ids=[i for i in range(9) if v[i]<2]
        assert len(ids) in (2,3) and v[4:7]==(2,2,2)
        keys=needed(v)
        rows=edges[keys[0]]
        if len(ids)==3:
            g=defaultdict(set);h=defaultdict(set)
            for i,j in edges[keys[1]]:g[i].add(j)
            for i,j in edges[keys[2]]:h[i].add(j)
            rows=[(i,j,k) for i,j in rows for k in g[i]&h[j]]
        assert len(rows)+len(edges[keys[0]])<2000000
        counts.append([v,len(rows)])
        for row in sorted(rows):
            t=[];loc=[]
            for p,k in zip(ids,row):
                key=k+v[p]*r['sizes'][p][0]
                loc.append([p,key])
                t.extend(z for z in triples(xs[p],pool[p][key]) if z[0]!='?')
            complete(t,0)
            anchors.append((loc,t))
    return counts,anchors

from collections import defaultdict
def native(runs,patterns):
    text=str(len(runs))+'\n'+'\n'.join(runs)+'\n'
    text+=''.join(' '.join(map(str,[len(p),*p]))+'\n' for p in patterns)
    output=subprocess.check_output([str(D/'distance')],text=True,input=text)
    return [list(map(int,s.split())) for s in output.splitlines()]

def dp(s,pat):
    d=list(range(len(pat)+1));count=0
    for c in s:
        e=[0]
        for j,bad in enumerate(pat):
            e.append(min(e[-1]+1,d[j+1]+1,d[j]+((bad>>(ord(c)-65))&1)))
        d=e;count+=d[-1]<=2
    return count

def replay(runs,patterns):
    # Bits encode possible source endpoints for each prefix of the panel.
    # Three guard bits separate runos. No transition consumes a guard.
    s='###'.join(runs)
    from functools import lru_cache
    masks={ord(c)-65:int.from_bytes(bytes(int(u==c) for u in s),'little') for c in set(s)-{'#'}}
    allbits=sum(masks.values())
    @lru_cache(maxsize=256)
    def allowed(f):
        z=allbits
        for bit in ones(f):
            if bit in masks:z^=masks[bit]
        return z
    out=[]
    # Compress byte-spaced masks to one bit per source position.
    for k in masks:
        b=bytearray((len(s)+7)//8)
        for i,u in enumerate(s):
            if ord(u)-65==k:b[i//8]|=1<<(i%8)
        masks[k]=int.from_bytes(b,'little')
    allbits=sum(masks.values())
    for pat in patterns:
        a=b=c=(1<<(len(s)+1))-1
        for j,f in enumerate(pat):
            ok=allowed(f)<<1
            u=(a<<1)&ok
            v=((b<<1)&ok)|a|(((a|u)&allbits)<<1)
            w=((c<<1)&ok)|b|(((b|v)&allbits)<<1)
            a,b,c=u,v,w
        counts=[]
        for r in runs:
            counts.append(bin(c&((1<<(len(r)+1))-1)).count('1'))
            c>>=len(r)+3
        out.append(counts)
    return out

def controls():
    for k in range(24):
        g=rng('distance',k)
        n=5+k%7 if k<12 else 135
        s=''.join(g.choices('ABCD',k=n))
        runs=[s,s[2:],s[:2]+'XY'+s[2:],'YY'+s[2:],s[:n//2],s[n//2:],''.join(g.choices('ABCDE',k=n+10))]
        patterns=[[63^(1<<(ord(c)-65)) for c in s],[g.randrange(32) for i in s]]
        ref=[[dp(u,p) for u in runs] for p in patterns]
        assert native(runs,patterns)==ref==replay(runs,patterns)
        assert all(ref[0][:4])
    return 24

def main():
    start=time.monotonic()
    report={'controls':controls()}
    counts,anchors=cheap()
    report.update(counts=counts,locations=[k for k,t in anchors])
    print(counts,flush=True)
    runs=[''.join(t for _,t in r) for l,c in [('EN',False),('FI',False),('EN',True)] for r in book(l,c)]
    alphabet=sorted(set(''.join(runs)))
    encoded=[s.translate(str.maketrans(''.join(alphabet),''.join(chr(65+i) for i in range(len(alphabet))))) for s in runs]
    xs=paths()
    for p in [4,5,6]:
        if not anchors:break
        x=xs[p];pat=[]
        for loc,t in anchors:
            ban=[]
            for u,v in zip(x,x[1:]):
                letters={c for c,a,b in t if (a==u)!=(b==v)}
                row={c for c in set(z[0] for z in t) if (c,u) in {(k,y) for k,y,_ in t} or (c,v) in {(k,y) for k,_,y in t}}-{c for c,a,b in t if (a,b)==(u,v)}
                assert letters==row
                ban.append(sum(1<<(ord(c)-65) for c in letters))
            pat.append(ban)
        hits=native(encoded,pat)
        assert hits==replay(encoded,pat)
        report[names[p]]=[sum(r) for r in hits]
        anchors=[a for a,r in zip(anchors,hits) if sum(r)]
        print(names[p],len(anchors),flush=True)
    report.update(survivors=len(anchors),seconds=time.monotonic()-start)
    (O/'distance.json').write_text(json.dumps(report)+'\n')
if __name__=='__main__':main()

"""Cross-check line-gap enumeration by reusing the bitset scan for each line."""
import link as c
import tile
from collections import Counter
import itertools, subprocess, json, time
from pathlib import Path
binary=Path('generated/work_W621/lines')


def mask(t):
    m=i=0
    for v,_ in t:
        if len(v)==2: m |= 1<<i
        i+=len(v)
    return m


def sequential(words,rows):
    data=[' '.join(words),str(len(rows))]+[' '.join(map(str,[len(row)]+list(row))) for row in rows]
    out=subprocess.check_output([binary],input='\n'.join(data).encode())
    hits=[tuple(map(int,line.split())) for line in out.splitlines()]
    assert len(set(hits))==len(hits)
    return set(hits)


from collections import defaultdict
from bisect import bisect_left


class Index:
    """Intersect posting lists for all contradictions, represented by packed bits."""
    def __init__(self,items):
        self.items=items
        n=len(items)
        data=defaultdict(lambda:bytearray((n+7)//8))
        for i,(p,j,t,y) in enumerate(items):
            byte,b=divmod(i,8)
            for a,x in zip(t,y):
                for key in [a,x,(a,x)]: data[key][byte]|=1<<b
        self.post={k:int.from_bytes(v,'little') for k,v in data.items()}
        self.n=n
        self.cache={}
        self.starts=[j for p,j,t,y in items]

    def match(self,t,y,lo=0):
        bits=((1<<self.n)-1)^((1<<bisect_left(self.starts,lo))-1)
        for a,x in zip(t,y):
            if (a,x) not in self.cache:
                # A local bijection makes intersection identical to the exact pair posting.
                self.cache[a,x]=(self.post.get(a,0)|self.post.get(x,0)) ^ self.post.get((a,x),0)
            bits &= ~self.cache[a,x]
            if not bits: break
        while bits:
            b=bits&-bits
            yield self.items[b.bit_length()-1]
            bits^=b


def combine(words,rows,side):
    first=tile.solve(words[:3],rows)[1]
    normal=tile.solve(words[3:],rows)[1]
    # Only B has a possible seam repeat. TA at the end of LONKAHUTA
    # cannot itself be flagged. A final A and an initial T cannot coincide.
    changed=[]
    if side==1:
        changed=[z for z in tile.solve(words[3:],rows,'TA')[1] if z[2][0]==('TA',1)]
    found=[]
    for p in range(len(rows)):
        regular=[v for v in normal if v[0]==p]
        idx=Index(sorted(regular))
        alt=Index(sorted([v for v in regular if v[2][0][0]!='TA']+[v for v in changed if v[0]==p]))
        for pp,j,t,y in first:
            if pp!=p: continue
            index=alt if side==1 and t[-1]==('TA',0) else idx
            for _,k,u,z in index.match(t,y,j+len(t)):
                assert c.base.code(t+u)==c.base.code(y+z)
                found.append((p,j,k-j-len(t),mask(t+u),t+u,y+z))
    return found


def joint(left,right,words):
    seen=Counter(); witness={}
    idx=Index(sorted((p,j,t,y) for p,j,g,m,t,y in right))
    for p,j,g,m,t,y in left:
        for q,k,u,z in idx.match(t,y):
            if q==p: continue
            assert c.base.conflict(t+u,y+z)[0]==len(t+u)
            a=tile.free(t,words[0],4)
            b=tile.free(u,words[1],0)
            n=len(c.transfers((t,a),(u,b))['outside'])
            lock=bool({v for v,f in zip(t,a) if not f}&{v for v,f in zip(u,b) if not f})
            for name,test in [('shared',True),('linked',n>=4),('lock',n>=4 and lock)]:
                if test:
                    seen[name]+=1
                    witness.setdefault(name,[p,j,g,m,q,k,mask(u)])
    return seen,witness


def plants(words):
    for i in range(1,25):
        r=c.rng('gap',i)
        symbols=r.sample(range(83),83)
        names={}; rows=[]; goals=[]
        for p,w in enumerate(words):
            width=i%2+1
            t=c.tokens(w,width,-1)[0]
            cut=len(c.tokens(w[:3],width,-1)[0])
            y=[names.setdefault(v,symbols[len(names)]) for v in t]
            g=(i//2+p)%6
            middle=r.sample([x for x in symbols if x not in y],g)
            rows.append(y[:cut]+middle+y[cut:])
            goals.append((p,0,g,mask(t)))
        found=[]
        for p,w in enumerate(words):
            a=combine(w,rows,p)
            assert goals[p] in {v[:4] for v in a}==sequential(w,rows)
            found.append([v for v in a if v[:4]==goals[p]])
        assert joint(*found,words)[0]['lock']==1


def main():
    start=time.monotonic()
    words=c.source()
    plants(words)
    rows=c.base.eyes()
    checked=json.loads((c.OUT/'tile.json').read_text())
    both=[]
    for p,w in enumerate(words):
        a=combine(w,rows,p)
        b=sequential(w,rows)
        assert len(a)==len(b) and {v[:4] for v in a}==b
        assert Counter(len(v[4]) for v in a if not v[2])==Counter({int(k):n for k,n in checked['local'][p]['by_length'].items()})
        both.append(a)
    out={}
    for width in [1,2,0]:
        left,right=[[v for v in a if not width or v[3]==mask(c.tokens(w,width,-1)[0])] for w,a in zip(words,both)]
        sizes=[Counter(v[0] for v in a) for a in [left,right]]
        pairs=sum(n*m for p,n in sizes[0].items() for q,m in sizes[1].items() if p!=q)
        out[width]=dict(local=[len(left),len(right)],sizes=sizes,pairs=pairs,joint=joint(left,right,words))
        print(width,out[width],flush=True)
    out['seconds']=time.monotonic()-start
    print(out['seconds'])
    (c.OUT/'lines.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__': main()

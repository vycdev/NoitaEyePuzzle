"""Find all common-domain windows by bitsets, then enforce per-word capacity."""
from fold import *
from functools import lru_cache
from itertools import combinations
from collections import defaultdict

@lru_cache(None)
def options(w):
    t={''.join(sorted(c)) for c in combinations(w,2)}
    if len(w)%2:t.update(w)
    return t

def positions(words):
    return [i for i,w in enumerate(words) for _ in range((len(w)+1)//2)]

def masks(words,idx):
    bits={}
    n=(len(idx)+7)//8
    for i,k in enumerate(idx):
        for t in options(words[k]):
            if t not in bits:bits[t]=bytearray(n)
            bits[t][i>>3]|=1<<(i%8)
    return [int.from_bytes(b,'little') for b in bits.values()]

def zeros(bits,n,y):
    if n<len(y):return
    groups=defaultdict(list)
    for i,x in enumerate(y):groups[x].append(i)
    starts=(1<<(n-len(y)+1))-1
    for g in sorted(groups.values(),key=len,reverse=True):
        if len(g)==1:break
        pool=0
        for b in bits:
            m=starts
            for j in g:
                m&=b>>j
                if not m:break
            pool|=m
        starts&=pool
        if not starts:return
    while starts:
        yield (starts&-starts).bit_length()-1
        starts &= starts-1

def pack(w,domains):
    @lru_cache(None)
    def rec(k,left,single):
        if k==len(domains):return True
        for t in domains[k]:
            if len(t)==1 and not single:continue
            u=left
            for a in t:u=u.replace(a,'',1)
            if len(u)+len(t)==len(left) and rec(k+1,u,single and len(t)==2):return True
        return False
    return rec(0,''.join(sorted(w)),len(w)%2)

def independent(w,domains):
    # Graft one dummy onto odd words. Each slot now consumes two physical bits.
    if len(w)%2:w+='!'
    pairs=defaultdict(list)
    for i,j in combinations(range(len(w)),2):
        pairs[''.join(sorted((w[i]+w[j]).strip('!')))].append((1<<i)|(1<<j))
    used={0}
    for d in reversed(domains):
        allowed=[m for t in d for m in pairs[t]]
        used={a|b for a in used for b in allowed if not a&b}
        if not used:return False
    return True

def failures(words,idx,y):
    cells=defaultdict(list)
    pool={}
    hist=Counter(y)
    for j,x in zip(idx,y):
        if hist[x]>1:
            cells[j].append(x)
            ts=options(words[j])
            pool[x]=pool.get(x,ts)&ts
            assert pool[x]
    bad=[]
    for j,g in cells.items():
        d=sorted([pool[x] for x in g],key=len)
        a=pack(words[j],d)
        if not a:
            assert not independent(words[j],d)
            bad.append(j)
    return bad

def main():
    start=perf_counter()
    _,yy,_=eyes()
    ref=json.loads((OUT/'pair.json').read_text())['rows']
    rows={key:[[] for _ in yy] for key in ref}
    tests=0
    vocab=[''.join(w) for n in range(1,8) for w in product('AB',repeat=n)]
    for w in vocab:
        ds=[options(q)&options(w) for q in ['A','B','AA','AB','BB','ABA','ABB']]
        for d in product(ds,repeat=min(3,(len(w)+1)//2)):
            assert pack(w,d)==independent(w,d)
            tests+=1
    for lang in BOOKS:
        vv=verse(lang)
        for h,words in enumerate(vv,1):
            idx=positions(words)
            bits=masks(words,idx)
            if h<13:
                z=stream(words,h%2,h//2%2)[0]
                i=rng('capacity'+lang,h).randrange(len(z)-W[0]+1)
                t=codes(z[i:i+W[0]])
                assert i in zeros(bits,len(idx),t)
                assert not failures(words,idx[i:i+len(t)],t)
            for rev in range(2):
                block=rows[lang+str(rev)]
                for k,wire in enumerate(yy):
                    y=wire[::-1] if rev else wire
                    for i in zeros(bits,len(idx),y):
                        bad=failures(words,idx[i:i+len(y)],y)
                        block[k].append([h,i,bad])
    for key,block in rows.items():
        for k,r in enumerate(block):
            assert len(r)==ref[key][k]['hist'].get('0',0)
            if r:assert r[0][:2]==ref[key][k]['best'][1:]
        print(key,Counter(len(item[-1]) for r in block for item in r))
    save('capacity',dict(rows=rows,elapsed=perf_counter()-start,tiny=tests,plants=24))
if __name__=='__main__':
    main()

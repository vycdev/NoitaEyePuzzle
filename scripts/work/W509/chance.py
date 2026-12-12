"""Exploratory null for the unrestricted transfer count."""
from capacity import *
from operator import or_
from functools import reduce

def bank(s,g):
    d=dict(zip(g,s))
    return d if all(d[h]==c for h,c in zip(g,s)) else None

def count(b,a,t):
    # Right masks encode all compatible task windows containing each glyph,
    # possibly at multiple positions. Process each observed title glyph once.
    right=[]
    same=defaultdict(int)
    compatible=defaultdict(int)
    seen=defaultdict(int)
    valid=0
    for pos,v in pairs(b,t):
        d=bank(t,v)
        if d is None: continue
        j=len(right)
        right.append(pos)
        bit=1<<j
        valid|=bit
        same[pos[0]]|=bit
        for h,c in d.items():
            compatible[h,c]|=bit
            seen[h]|=bit
    allow={(h,c):valid^(seen[h]^compatible[h,c]) for h in seen for c in set(a)}
    result=[0,0]
    for (p,x,ra),u in pairs(b,a):
        d=bank(a,u)
        if d is None: continue
        m=valid
        for item in d: m&=allow.get((item,d[item]),valid)
        while m:
            low=m&-m
            j=low.bit_length()-1
            q,y,rt=right[j]
            m-=low
            if p==q and not(x+len(a)<=y or y+len(t)<=x): continue
            # Reversal leaves the count of reused task letters unchanged.
            if sum(h in d for h in b[q][y:y+len(t)])>=4:
                result[int(p!=q)]+=1
    return result

def literal(b,a,t):
    res=[0,0]
    for (p,x,_),u in pairs(b,a):
        for (q,y,_),v in pairs(b,t):
            if p==q and not(x+len(a)<=y or y+len(t)<=x): continue
            if sum(h in u for h in v)<4: continue
            if len(set(zip(u+v,a+t)))==len(set(u+v)):
                res[int(p!=q)]+=1
    return res

def periods(b):
    ref=json.loads((OUT/'capacity.json').read_text())
    out={}
    for key,(p,x,ra,q,y,rt,_) in ref[B]['witnesses'].items():
        u=b[p][x:x+len(B)][::1-2*ra]
        v=b[q][y:y+len(T)][::1-2*rt]
        options={}
        for c in sorted(set(B+T)):
            l=[h for h,z in zip(u,B) if z==c]
            r=[h for h,z in zip(v,T) if z==c]
            options[c]=[(k,i) for k in range(1,len(l+r)+1) for i in range(k)
                if partition(l+r)==partition([j%k for j in range(len(l))]+[(j+i)%k for j in range(len(r))])]
        out[key]=options
    return out

def packet(b,pairs2):
    out=[count(b,a,t) for a,t in pairs2]
    return tuple(map(sum,zip(*out)))

def main():
    tic=time.monotonic()
    pool,_=pools()
    bodies,c,h=load()
    observed=packet(bodies,PAIRS)
    assert observed==(1,1)
    result=dict(observed=observed,periods=periods(bodies))
    print(result,flush=True)
    for arm in ('N','K','permute'):
        hist=Counter()
        for i in range(999):
            r=rng(arm,i)
            b=bodies
            pair=PAIRS
            if arm=='N': b=shuffled(bodies,r)
            else:
                u,v,w=[replacement(r,s,pool) if arm=='K' else ''.join(r.sample(s,len(s))) for s in (A,B,T)]
                pair=((u,w),(v,w))
            got=packet(b,pair)
            hist[got]+=1
            if i in (0,499,998):
                small=[z[:45] for z in b[i%7:i%7+3]]
                for a,t in pair: assert literal(small,a,t)==count(small,a,t)
        result[arm]=dict(hist={str(k):v for k,v in sorted(hist.items())},
                        p=[(1+sum(v for k,v in hist.items() if k[j]>=observed[j]))/1000 for j in range(2)])
        print(arm,result[arm]['p'],time.monotonic()-tic,flush=True)
    result['seconds']=time.monotonic()-tic
    (OUT/'chance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__': main()

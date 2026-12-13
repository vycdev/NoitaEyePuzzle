"""Exact packed enumeration over permitted roles. Each bit is one menu entry."""
from itertools import product
from functools import lru_cache
import json
from common import OUT,eyes

def swap(m):
    return (m>>2)|((m&3)<<2)

def menus():
    for m in product(range(1,16),repeat=4):
        if m>tuple(map(swap,m)):continue
        if m[0]|m[1]|m[2]|m[3]!=15:continue
        yield m

def cost(m):return sum(bin(x).count('1') for x in m)-4

def table(ms):
    def pack(x,mask):
        return int(''.join('1' if m[x]&mask else '0' for m in reversed(ms)),2)
    return [[pack(x,1<<r) for r in range(4)] for x in range(4)]

def combine(d,k,b):
    if b:d[k]=d.get(k,0)|b

def panel(t,roles,allbits):
    @lru_cache(None)
    def parse(i,end):
        if i==end:return {0:allbits}
        out={}
        p,x=t[i]
        for j in range(i+1,end,2):
            q,y=t[j]
            if q==p+1:continue
            for z in range(2):
                typ=1<<z
                same=roles[x][2*z]&roles[y][2*z+1]
                if not same:continue
                for u,v in parse(i+1,j).items():
                    f=u|typ
                    if f&3==3:f|=4
                    for a,b in parse(j+1,end).items():
                        combine(out,a|f,same&v&b)
        return out
    result=parse(0,len(t))
    parse.cache_clear()
    return result

def packet(ts,roles,allbits):
    dp={(0,0,False):allbits}
    for t in sorted(ts,key=len):
        flags=panel(t,roles,allbits)
        nxt={}
        for (u,v,n),bits in dp.items():
            for f,m in flags.items():
                combine(nxt,(min(3,u+(f&1)),min(3,v+bool(f&2)),n or bool(f&4)),bits&m)
        dp=nxt
        if not dp:break
    return dp.get((3,3,True),0)

def replay(ts,m):
    options=[]
    for t in ts:
        states={((),0)}
        for i,(p,x) in enumerate(t):
            nxt=set()
            for s,f in states:
                if s and s[-1][1]+1<p and m[x]&s[-1][0]:
                    nxt.add((s[:-1],f))
                if len(s)<len(t)-i:
                    for op in (1,4):
                        if op&m[x]:
                            nxt.add((s+((op*2,p),),f|(1 if op==1 else 2)|
                                     (4 if s and s[-1][0]!=op*2 else 0)))
            states=nxt
        options.append([f for s,f in states if not s])
    for seq in product(*options):
        if max(seq)>=4 and all(sum(bool(f&x) for f in seq)>=3 for x in (1,2)):return True
    return False

if __name__=='__main__':
    rows,_=eyes()
    sets=json.loads((OUT/'flexible.json').read_text())['hits']
    ms=sorted(menus(),key=cost)
    print(len(ms),len(sets),flush=True)
    roles=table(ms)
    best=99
    opt=[]
    for ranks in sets:
        ts=[[(i,ranks.index(x)) for i,x in enumerate(r) if x in ranks] for r in rows]
        bits=packet(ts,roles,(1<<len(ms))-1)
        if best==99:assert bits
        while bits:
            j=(bits&-bits).bit_length()-1
            if cost(ms[j])>best:break
            if cost(ms[j])<best:
                best=cost(ms[j])
                opt=[]
            assert replay(ts,ms[j])
            opt.append((ranks,ms[j]))
            bits&=bits-1
        if best<cost(ms[-1]):
            ms=[m for m in ms if cost(m)<=best]
            roles=table(ms)
    print(best,len(opt),len(set(tuple(t[0]) for t in opt)),opt[:3])
    (OUT/'roles.json').write_text(json.dumps(dict(minimum=best,menu_through_min=len(ms),opt=opt))+'\n')

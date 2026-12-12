"""A necessary test with no initial list. Track only previously emitted cards."""
from itertools import permutations, product
from functools import lru_cache
import time,json
import trial as T
import replay as R
import returns as U

LENIENT=U.SETS[1]|U.SETS[2]


def rotate(mask,z,m):
    return (mask>>z)|((mask&((1<<z)-1))<<(m-z))


def emission(domain,c,allowed):
    seen=0
    for v in domain.values():
        if v&(v-1)==0:
            seen|=v
    own=domain.get(c,allowed)
    if c in domain and own&(own-1)==0:
        # Another singleton on this card must still be excluded.
        if any(j!=c and w==own for j,w in domain.items()):
            return 0
        seen&=~own
    return allowed&own&~seen


def step(domain,c,allowed,b,z,m):
    j=emission(domain,c,allowed)
    if not j:
        return None
    less=(1<<(j.bit_length()-1))-1
    more=~(2*(j&-j)-1)
    new={}
    for label,v in domain.items():
        if c==label:
            continue
        if b:
            w=(v&less)|((v&more)>>1)
        else:
            w=((v&less)<<1)|(v&more)
        if not w:
            return None
        new[label]=rotate(w,z,m)
    new[c]=1<<((b*(m-1)-z)%m)
    return new


@lru_cache(None)
def move(j,b,m):
    row=list(range(m))
    a=row.pop(j)
    row.insert((m-1)*b,a)
    return [row.index(p) for p in range(m)]


@lru_cache(maxsize=60000)
def direct_step(v,reads,b,z,m):
    positions=set()
    for j in reads:
        row=move(j,b,m)
        for p in v:
            if j!=p:
                positions.add((row[p]-z)%m)
    return frozenset(positions)


def check(before,c,allowed,b,z,m):
    reads=allowed&before.get(c,allowed)
    for label,v in before.items():
        if label!=c and len(v)==1:
            reads=reads-v
    if not reads:
        return None
    new={}
    for label,v in before.items():
        if label!=c:
            w=direct_step(v,reads,b,z,m)
            if not w:
                return None
            new[label]=w
    new[c]=frozenset([(b*(m-1)-z)%m])
    return new


def scan(x,k,b,r,S,m=83,all_starts=True):
    alphabet=[frozenset((p+z)%m for p in S) for z in k]
    masks=[sum(1<<p for p in s) for s in alphabet]
    stops=[]
    steps=0
    for i in range(len(x) if all_starts else 1):
        possible={}
        replay={}
        for j in range(i,len(x)):
            h=j%len(k)
            z=k[h]*r
            steps+=1
            possible=step(possible,x[j],masks[h],b,z,m)
            replay=check(replay,x[j],alphabet[h],b,z,m)
            if possible is None:
                assert replay is None
                stops.append(j)
                break
            assert replay and possible=={a:sum(1<<v for v in p) for a,p in replay.items()}
        else:
            stops.append(len(x))
    return stops,steps


def pack(stops):
    intervals=[]
    a=0
    for end,start in sorted((j,i) for i,j in enumerate(stops) if j<len(stops)):
        if start>=a:
            intervals.append((start,end))
            a=end+1
    dp=[0]*(len(stops)+1)
    for i in reversed(range(len(stops))):
        j=stops[i]
        dp[i]=dp[i+1] if j==len(stops) else max(dp[i+1],1+dp[j+1])
    assert len(intervals)==dp[0]
    return intervals


def tiny():
    k=(1,3,2)
    S={0,1}
    n=0
    for b,r in product(range(2),repeat=2):
        for d in permutations(range(4)):
            for p in product(sorted(S),repeat=5):
                row=list(d)
                x=[]
                for i,u in enumerate(p):
                    z=k[i%3]
                    c=row.pop((u+z)%4)
                    x.append(c)
                    row.insert(3*b,c)
                    if r:
                        row=row[z:]+row[:z]
                stops,_=scan(x,k,b,r,S,4)
                assert stops==[len(x)]*len(x)
                for j in range(len(x)):
                    y=x[:]
                    y[j]=(y[j]+1)%4
                    assert len(pack(scan(y,k,b,r,S,4)[0]))<=1
                n+=1
    return n


def main():
    start=time.monotonic()
    report={'tiny':tiny(),'settings':[]}
    print(report)
    xs=R.inputs()
    for h,(key,e,r) in enumerate(T.menu(T.KEYS)):
        k=tuple(map(T.A.index,key))
        b=int(e=='back')
        for p in T.verse():
            x=next(v for i in range(len(p)-134) if T.legal(v:=T.cipher(p[i:i+135],key,e,r,encrypt=True)))
            assert scan(x,k,b,r,LENIENT,all_starts=False)[0]==[len(x)]
            assert scan(T.damage(x,60),k,b,r,LENIENT,all_starts=False)[0][0]>=60
        row=[]
        for x in xs:
            stops,n=scan(x,k,b,r,LENIENT)
            intervals=pack(stops)
            bad=[(i,j) for i,j in U.pairs(x) if U.domain(x,i,j,k,b,r).isdisjoint(LENIENT)]
            for i,j in bad:
                assert stops[i]<=j
            row.append(dict(steps=n,ends=stops,packing=intervals,forced=bad))
        print(h,[len(v['packing']) for v in row],[len(v['forced']) for v in row],flush=True)
        report['settings'].append(row)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (T.DEST/'lenient.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__':
    main()

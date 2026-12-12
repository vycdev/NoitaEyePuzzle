"""Independent bitset existence test for clause-only null packets."""
from collections import Counter,defaultdict
from itertools import combinations
from functools import lru_cache
import random,hashlib,time,json
import replay,screen

@lru_cache(maxsize=2048)
def table(row,indices):
    # Each bit refers to a way to place all copies of one letter.
    where=defaultdict(list)
    for i,x in enumerate(row):
        where[x].append(i)
    choices=[]
    exclude=defaultdict(int)
    width=len(row)-19
    below=[[0]*width for i in indices]
    for x,sites in where.items():
        for pick in combinations(sites,len(indices)):
            d=tuple(j-i for i,j in zip(indices,pick))
            if d[0]<0 or d[-1]>=width or tuple(sorted(d))!=d:
                continue
            bit=1<<len(choices)
            choices.append((x,d))
            exclude[x]|=bit
            for v,h in zip(below,d):
                v[h]|=bit
    for v in below:
        for i in range(1,width):
            v[i]|=v[i-1]
    return choices,dict(exclude),below

def possible(row,t):
    # Pair compatibility requires each selected delay to be at least
    # every preceding delay and at most each following delay.
    group=defaultdict(list)
    for i,c in enumerate(t):
        group[c].append(i)
    keys=[tuple(ix) for ix in group.values()]
    data=[table(row,ix) for ix in keys]
    init=[(1<<len(c))-1 for c,_,_ in data]
    if 0 in init:
        return False
    links={}
    for i,u in enumerate(keys):
        for j,v in enumerate(keys):
            if i==j:
                continue
            tests=[]
            for h,p in enumerate(v):
                a=sum(k<p for k in u)
                tests.append((data[j][2][h],a-1,a if a<len(u) else None))
            links[i,j]=tests
    # A singleton has only one position, so it is cheap to postpone it.
    klist=tuple(range(len(keys)))
    def step(rem,domains):
        if len(rem)<=1:
            return True
        i=min(rem,key=lambda z:(len(keys[z])==1,bin(domains[z]).count('1')))
        rest=tuple(z for z in rem if z!=i)
        active=domains[i]
        while active:
            bit=active&-active
            active^=bit
            v,delay=data[i][0][bit.bit_length()-1]
            new=domains.copy()
            for j in rest:
                mask=domains[j]&~data[j][1].get(v,0)
                for below,lo,hi in links[i,j]:
                    if lo>=0 and delay[lo]:
                        mask&=~below[delay[lo]-1]
                    if hi is not None:
                        mask&=below[delay[hi]]
                if not mask:
                    break
                new[j]=mask
            else:
                if step(rest,new):
                    return True
        return False
    return step(klist,init)

def draw(b,arm,i):
    r=random.Random(int(hashlib.sha256(f'W526|{arm}|{i}'.encode()).hexdigest(),16))
    packet=[]
    for v in b.values():
        u=v
        if arm=='N':
            while True:
                a=list(v[1:])
                r.shuffle(a)
                u=v[:1]+a
                if all(u[k]!=u[k-1] for k in range(1,len(u))):
                    break
        packet.append(tuple(u[1:]))
    mid=[]
    for s in (['SAUNA','SYSTEM','ON'] if arm=='I' else ['SAUNASYSTEMON']):
        a=list(s)
        if arm!='N':
            r.shuffle(a)
        mid+=a
    return packet,''.join(mid)

def main():
    start=time.monotonic()
    report={}
    b=replay.read()
    check=json.loads((screen.OUT/'check_clause.json').read_text())
    for k,row in b.items():
        for m in screen.MODES:
            assert possible(tuple(row[1:]),screen.tokens(m)[8:])==(k+m in check)
    for arm in 'TIN':
        counts=Counter()
        digest=hashlib.sha256()
        for i in range(999):
            packet,mid=draw(b,arm,i)
            patterns=[screen.tokens(m,mid)[8:] for m in screen.MODES]
            decisions=[[possible(w,t) for t in patterns] for w in packet]
            digest.update(bytes(sum(decisions,[])))
            counts[sum(map(any,decisions))]+=1
            if (i+1)%200==0:
                print(arm,i+1,time.monotonic()-start,flush=True)
        report[arm]=dict(hist=counts,rank=(1+sum(v for k,v in counts.items() if k>=3))/1000,
                         digest=digest.hexdigest())
        print(arm,report[arm],flush=True)
    report['seconds']=time.monotonic()-start
    (screen.OUT/'null_replay.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    main()

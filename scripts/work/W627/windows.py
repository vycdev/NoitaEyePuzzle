"""Common-seed local feasibility. Retain lengths and coordinates only."""
import itertools, json, time
from trial import ABC, OUT, MENU, books, load, ring, route, L
ALL=(1<<83)-1
BANKS=[set(range(30)),set(range(30))|{ABC.index(c) for c in '''!"'(),-.:;?'''}]
KEYS=[0,1,4,5,40,41,44,45]

def cells(row,key,bank):
    # For each seed entry and visit chain use affine intercept and sign.
    count=[0]*5
    prev=[0]*45
    result=[]
    for c,j in zip(row,itertools.cycle(route(key))):
        r=count[j]
        count[j]+=1
        k=9*j+r%9
        z=(c-prev[k])%83
        if key[-1]=='P':
            prev[k]=z
        else:
            prev[k]=c
        if key[-1]=='C' and r>=9:
            a=ALL if z in bank else 0
        else:
            a=sum(1<<(((-1)**(r//9)*(z-y))%83) for y in bank)
        result.append((k,a))
    return result

def independent(row,key,bank):
    # Try 83 constant initial vectors. Because each output uses a
    # single original slot at most, this exhausts its possible images.
    d,o,r,_,f=key
    times=[[] for _ in range(5)]
    for i in range(len(row)):
        times[(o+ord(d[::r][i%len(d)]))%5].append(i)
    ids=[None]*len(row)
    ok=[0]*len(row)
    for s in range(83):
        for j,idx in enumerate(times):
            tape=[s]*9
            for z,t in enumerate(idx):
                b=(row[t]-tape[z])%83
                tape.append(b if f=='P' else row[t])
                ids[t]=j*9+z%9
                if b in bank:ok[t]|=1<<s
    return list(zip(ids,ok))

def target(v,length,head):
    bags=[]
    for panel,c in enumerate(v):
        starts=[]
        for t in range(min(1 if head else 200,len(c)+1-length)):
            masks=[ALL]*45
            for k,a in c[t:t+length]:
                masks[k]&=a
                if not masks[k]:break
            else:
                starts.append((t,masks))
        bags.append(starts)
    for i,j,k in itertools.combinations(range(9),3):
        for x,a in bags[i]:
            for y,b in bags[j]:
                ab=[u&w for u,w in zip(a,b)]
                if 0 in ab:continue
                for z,c in bags[k]:
                    if all(u&w for u,w in zip(ab,c)):
                        return [[i,x],[j,y],[k,z]]
    return None

def second(v,length,head):
    # A bit in a slot/rank column identifies a window which accepts
    # that initial value. Simultaneously filter all possible third windows.
    pool=[]
    col=[[0]*83 for _ in range(45)]
    same=[0]*9
    for i,c in enumerate(v):
        for t in range(len(c)-length+1):
            if t and head:break
            values={}
            for j in range(t,t+length):
                k,a=c[j]
                values[k]=values.get(k,ALL)&a
            if 0 in values.values(): continue
            bit=1<<len(pool)
            same[i]|=bit
            pool.append((i,t,values))
            for k,a in values.items():
                a^=ALL
                while a:
                    lo=a&-a
                    col[k][lo.bit_length()-1]|=bit
                    a-=lo
    later=[sum(same[j+1:]) for j in range(9)]
    pairs=0
    for ia,(i,x,a) in enumerate(pool):
        for j,y,b in pool[ia+1:]:
            if j==i or not later[j]:continue
            pairs+=1
            rest=later[j]
            for k in a.keys()|b.keys():
                shared=a.get(k,ALL)&b.get(k,ALL)
                possible=0
                while shared and possible!=rest:
                    lo=shared&-shared
                    possible|=rest&~col[k][lo.bit_length()-1]
                    shared-=lo
                rest=possible
                if not rest:break
            if rest:return True,pairs,len(pool)
    return False,pairs,len(pool)

def longest(v,head):
    lo,hi=0,1+sorted(map(len,v))[-3]
    while lo+1<hi:
        m=(lo+hi)//2
        if target(v,m,head):lo=m
        else:hi=m
    w=target(v,lo,head)
    assert w and second(v,lo,head)[0]
    assert not target(v,hi,head)
    feasible,pairs,pool=second(v,hi,head)
    assert not feasible
    return dict(m=lo,witness=w,next_viable_windows=pool,next_pairs=pairs)

def run():
    start=time.perf_counter()
    rows=list(load().values())
    k=list(books())
    result={}
    for idx in KEYS:
        key=MENU[idx]
        for bank in BANKS:
            assert len(bank) in (30,41)
            for book in k:
                controls=[ring(a[:n-1],key,True)[0] for a,n in zip(book,L)]
                sample=[cells(row,key,bank) for row in controls]
                assert target(sample,117,True) and second(sample,117,True)[0]
            v=[cells(row[1:],key,bank) for row in rows]
            assert v==[independent(row[1:],key,bank) for row in rows]
            record=[longest(v,head) for head in (True,False)]
            print(idx,len(bank),[x['m'] for x in record],flush=True)
            result[f'{idx}-{len(bank)}']=record
    result['seconds']=time.perf_counter()-start
    print(result['seconds'])
    (OUT/'windows.json').write_text(json.dumps(result)+'\n')
if __name__=='__main__':run()

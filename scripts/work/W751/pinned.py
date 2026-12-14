"""Follow-up 8. Pinned tail and local slot supports for the remaining triple."""
from anydeck import *

TAIL=(50,80,36,76,63,34,27,77,33)
PINS={c:74+j for j,c in enumerate(TAIL)}
PAIRS=list(itertools.combinations(range(82),2))
INDEX={tuple(sorted(q)):i for i,q in enumerate(PAIRS)}
ALL=(1<<len(PAIRS))-1
HEAD=(1<<74)-1


def shape(event):
    d=dict(PINS)
    return tuple(d.setdefault(v,len(d)-len(PINS)) for v in event)


def packpairs(s):
    same=any(i==j for i,j in s)
    return same,sum(1<<INDEX[p] for p in s if p[0]!=p[1])


@lru_cache(None)
def inequality(x,y,a,b):
    # Pick positions of emitted glyphs. Each predecessor then has a range
    # according to its comparison sign. Test the two ranges for a matching.
    def positions(v):
        return [v] if v>=74 else range(74)
    s=set()
    for i in positions(x):
        for j in ([i] if x==y else positions(y)):
            if x!=y and i==j:
                continue
            free=HEAD&~((1<<i)|(1<<j))
            def sides(c,t):
                if c in (x,y) or c>=74:
                    q=i if c==x else j if c==y else c
                    return [(int(q<t),1<<q)]
                below=(1<<t)-1
                return [(0,free&~below),(1,free&below)]
            r=sides(b,j)
            for da,u in sides(a,i):
                for db,v in r:
                    if u and v and (u&v if a==b else (u|v).bit_count()>=2):
                        s.add(tuple(sorted((i-da,j-db))))
    return packpairs(s)


@lru_cache(None)
def direct_slots(x,y,a,b):
    # Only the relative order of free predecessors with respect to emitted
    # cards matters. Two representatives per open interval suffice.
    s=set()
    for i in range(83) if x<74 else [x]:
        if i>=74 and x<74:
            continue
        for j in ([i] if x==y else range(74) if y<74 else [y]):
            if x!=y and j==i:
                continue
            fixed={x:i,y:j}
            ends=[-1]+sorted({p for p in (i,j) if p<74})+[74]
            rep=[q for l,r in zip(ends,ends[1:]) for q in range(l+1,min(l+3,r))]
            def get(c):
                if c in fixed:
                    return [fixed[c]]
                if c>=74:
                    return [c]
                return rep
            for u,v in itertools.product(get(a),get(b)):
                if (a==b)!=(u==v):
                    continue
                q=i if i<u else i-1
                r=j if j<v else j-1
                s.add((q,r) if q<=r else (r,q))
    return packpairs(s)


@lru_cache(None)
def endpoints(cards):
    pinned={PINS[v] for v in cards if v in PINS}
    need=len(cards)-len(pinned)
    bits=0
    for k,(i,j) in enumerate(PAIRS):
        possible={i,j,i+1,j+1}
        if pinned<=possible and sum(v<74 for v in possible)>=need:
            bits|=1<<k
    return bits


def combined(route,rows,start,masks):
    # Candidate collapse set and disjunctions of events needing a merge.
    fn=inequality if route=='a' else direct_slots
    allowed=ALL
    clauses=set()
    for (x,y),mask in zip(itertools.combinations(rows,2),masks):
        last=None
        for block in range(30):
            equal=mask>>block&1
            possible=0
            for i in range(start+3*block,start+3*block+3):
                if i==start or (x[i]==y[i] and x[i-1]==y[i-1]):
                    last=None
                    continue
                event=x[i],y[i],x[i-1],y[i-1]
                plain,merges=fn(*shape(event))
                if not equal:
                    possible|=merges
                    last=None
                    continue
                now=tuple(sorted(set(event[:2]))),merges
                if not plain:
                    clauses.add((now,))
                if last and x[i]!=y[i] and event[:2]!=event[3:1:-1]:
                    clauses.add((last,now))
                last=now if x[i]!=y[i] else None
            if not equal:
                if not possible:
                    return False
                if possible.bit_count()==1:
                    allowed&=~possible
    clauses=sorted(clauses,key=len)
    if route=='a':
        def recurse(j,labels,choices):
            if not choices:
                return False
            if j==len(clauses):
                return True
            for cards,merges in clauses[j]:
                union=labels|set(cards)
                if len(union)<=4 and (choices&merges):
                    if recurse(j+1,union,choices&merges&endpoints(tuple(sorted(union)))):
                        return True
            return False
        return recurse(0,set(),allowed)
    # Independent sweep of unordered special positions, with possible
    # support unions propagated locally across all clauses.
    for k,(i,j) in enumerate(PAIRS):
        if not (allowed>>k)&1:
            continue
        slots={i,i+1,j,j+1}
        known={TAIL[q-74] for q in slots if q>=74}
        budget=len(slots)-len(known)
        states={frozenset()}
        for clause in clauses:
            options=[]
            for cards,valid in clause:
                if valid>>k&1 and all(c not in PINS or c in known for c in cards):
                    options.append(frozenset(cards)-known)
            states={s|a for s in states for a in options if len(s|a)<=budget}
            if not states:
                break
        if states:
            return True
    return False


def positive():
    rng=random.Random(751)
    tests=0
    for lang,spaces,text in corpus('a'):
        for start in [1,3]:
            for trial in range(3):
                deck=list(set(range(83))-set(TAIL))
                rng.shuffle(deck)
                deck+=list(TAIL)
                if deck[0]==66:
                    deck[0],deck[1]=deck[1],deck[0]
                p0,p1=[(4,5),(21,76),(74,81)][trial]
                base=[i for i in range(82) if i!=p1]
                rows=[]
                letters=[bytearray(text[i:i+120]) for i in rng.sample(range(len(text)-120),3)]
                for s in letters[1:]:
                    s[:32]=letters[0][:32]
                    s[48:60]=letters[0][48:60]
                paths=[[] for _ in letters]
                for k in range(30):
                    used={}
                    for j,t in enumerate(letters):
                        key=bytes(t[4*k:4*k+4])
                        if key not in used:
                            triple=(p0,*rng.sample(base,2))
                            while triple in used.values():
                                triple=(p0,*rng.sample(base,2))
                            used[key]=triple
                        paths[j].extend(p1 if z==p0 and j==1 else z for z in used[key])
                for i,path in enumerate(paths):
                    rows.append(ind.write_slots(deck,[TAIL[i]]+([66,5] if start==3 else []),path))
                masks=[eq_a(bytes(a+b),0,120) for a,b in itertools.combinations(letters,2)]
                assert combined('a',rows,start,masks) and combined('b',rows,start,masks)
                tests+=1
    return tests


def run():
    t0=time.process_time()
    assert tuple(p.inputs()[1]['D9'][74:])==TAIL
    tests=positive()
    print('passed plants',tests,time.process_time()-t0,flush=True)
    records=[]
    for route in 'ab':
        cpu=time.process_time()
        out=[]
        wires=(p.w.load_messages() if route=='a' else p.w.load_trigrams())[:3]
        old=json.loads((OUT/('anydeck_'+route+'.json')).read_text())['rows']
        for lang,s,t in corpus(route):
            for start in (1,3):
                patterns=Counter()
                @lru_cache(None)
                def test(v,w,u):
                    return combined(route,wires,start,(v,w,u))
                def record(v,w,u):
                    patterns[v,w,u]=test(v,w,u)
                    return patterns[v,w,u]
                counts,_,_=inspect(route,t,wires,start,30,record)
                prior_row=next(r for r in old if r[:4]==[lang,s,start,30])
                assert counts[:4]==prior_row[4][:4]
                out.append([lang,s,start,prior_row[4][4],counts[-1],len(patterns),sum(patterns.values())])
                print(route,out[-1],flush=True)
        records.append(out)
        save('pinned_'+route,dict(rows=out,plants=tests,fields='lang spaced start loose pinned unique_masks compatible_masks',
                                cpu=time.process_time()-cpu))
    assert records[0]==records[1]
    # Compare supports even for domains eliminated by early contradiction.
    domains=set()
    for x,y in itertools.combinations(wires,2):
        for i in range(2,93):
            if x[i]==y[i] and x[i-1]==y[i-1]:
                continue
            q=shape([x[i],y[i],x[i-1],y[i-1]])
            assert inequality(*q)==direct_slots(*q)
            domains.add(q)
    save('pinned_checks',dict(domains=len(domains),plants=tests,cpu=time.process_time()-t0))
    print(len(domains),time.process_time()-t0)


if __name__=='__main__':
    run()

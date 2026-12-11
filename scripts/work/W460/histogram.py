"""Exact finite experiment conditional on observed endpoint multisets."""
from functools import lru_cache
from itertools import permutations
from math import comb,lcm
from screen import load, Random, save, Counter, perf_counter, clean, score
from power import SEAMS, ARMS, hits
from envelope import signature, envelope

# Bits: 1 neighbor before the block, 2 leftmost forced symbol / previous
# draw in a reverse walk, 4 already used in the injection.
def norm(items):
    return tuple(sorted((n,r) for n,r in items if n or r&3))


def advance(state,pending,key):
    n,r = key
    rest = list(state)
    rest.remove(key)
    if pending:
        size,flag = pending[0]
        if r&4 or n<size:
            return
        return norm(rest+[(n-size,r|4|flag)]),pending[1:]
    if n==0 or r&2:
        return
    return norm([(a,b&1) for a,b in rest]+[(n-1,(r&1)|2)]),()


@lru_cache(None)
def ways(state,pending):
    if not pending and not any(n for n,r in state):
        return int(not any(r&3==3 for n,r in state))
    total = 0
    for key,k in Counter(state).items():
        nxt = advance(state,pending,key)
        if nxt:
            total+=k*ways(*nxt)
    return total


def init(word,left,y):
    # The last label is fixed. Other classes are assigned largest first.
    counts = Counter(word)
    last = word[-1]
    shapes = Counter(y)
    counts[last]-=shapes.pop(y[-1])
    if counts[last]<0:
        return None
    ids = sorted(shapes,key=shapes.get,reverse=True)
    pending = tuple((shapes[v],2*int(v==y[0])) for v in ids)
    labels = {a:(n,int(a==left)+(4+2*int(y[0]==y[-1]) if a==last else 0))
              for a,n in counts.items()}
    return labels,pending,ids


def mass(word,left,y):
    start = init(word,left,y)
    if start is None:
        return 0
    labels,pending,_ = start
    return ways(norm(labels.values()),pending)


def sample(word,left,y,rng):
    labels,pending,ids = init(word,left,y)
    f = {y[-1]:word[-1]}
    prefix = []
    state = norm(labels.values())
    while pending or any(n for n,r in state):
        draw = rng.randrange(ways(state,pending))
        for key,k in Counter(state).items():
            nxt = advance(state,pending,key)
            if not nxt:
                continue
            weight = k*ways(*nxt)
            if draw<weight:
                a = rng.choice([v for v in labels if labels[v]==key])
                break
            draw-=weight
        else:
            raise AssertionError
        n,r = key
        if pending:
            f[ids[len(ids)-len(pending)]] = a
            size,flag = pending[0]
            labels[a] = (n-size,r|4|flag)
        else:
            labels = {v:(q,t&1) for v,(q,t) in labels.items()}
            labels[a] = (n-1,(r&1)|2)
            prefix.append(a)
        state,pending = nxt
    x = prefix[::-1]+[f[v] for v in y]
    assert clean([left]+x) and Counter(x)==Counter(word) and x[-1]==word[-1]
    return x


def tiny():
    tested = 0
    for word in ([1,2,1,3,2,1],[1,2,3,4,1,2,3],[2,1,2,1,2,3,1],[1,2,3,4,5,1,2]):
        for left in range(6):
            pool = [list(v)+word[-1:] for v in set(permutations(word[:-1])) if clean([left,*v,word[-1]])]
            for w in range(1,len(word)+1):
                freq = Counter(signature(x[-w:]) for x in pool)
                for sig in set(freq)|{signature(word[-w:]),signature(list(range(w)))}:
                    assert mass(word,left,sig[::-1])==freq[sig]
                    tested+=1
    return tested


def blocks(packet):
    data = []
    for e in SEAMS:
        i,j = e
        size = max(w for w,s in ARMS[e])
        x,left = packet[i][-size:],packet[i][-size-1]
        total = mass(x,left,[0])
        legal = []
        for w,s in ARMS[e]:
            y = packet[j][s:s+w]
            count = mass(x,left,y)
            if count:
                legal.append((y,count))
        print(e,size,total,len(legal),flush=True)
        if legal:
            data.append((i,x,left,total,legal))
    return data


def prepare(data):
    scale = lcm(*(len(arms)*n for _,x,left,total,arms in data for y,n in arms))
    tables = []
    obs = prev = 0
    for i,x,left,total,arms in data:
        remaining = {b'':total}
        weights = {b'':(0,False)}
        actual = 0
        for y,n in sorted(arms,key=lambda row:len(row[0])):
            code = signature(y)
            z = total*(scale//(len(arms)*n))
            if code not in weights:
                p = max((u for u in remaining if code.startswith(u)),key=len)
                remaining[p]-=n
                remaining[code] = n
                weights[code] = weights[p]
            val,rich = weights[code]
            weights[code] = val+z,rich or hits(y)>=4
            if score(x[-len(y):],y)>=0:
                actual+=z
        table = Counter()
        for code,n in remaining.items():
            assert n>=0
            if n:
                table[weights[code]]+=n
        assert sum(table.values())==total and sum(z*n for (z,h),n in table.items())==scale*total
        tables.append(table)
        obs+=prev*actual
        prev+=actual
    return scale,tables,obs


def check(data,scale,result,obs,cut):
    rng = Random(46011)
    sims = []
    for alt in (0,1):
        outcomes = [0]*3
        for _ in range(10000):
            planted = rng.sample(range(len(data)),2) if alt else []
            prev = val = rich = 0
            for k,(i,x,left,total,arms) in enumerate(data):
                if k in planted:
                    u = sample(x,left,rng.choice(arms)[0],rng)
                else:
                    v = x[:-1]
                    while True:
                        rng.shuffle(v)
                        u = v+x[-1:]
                        if clean([left]+u):
                            break
                a = 0
                flag = False
                for y,n in arms:
                    h = score(u[-len(y):],y)
                    if h>=0:
                        a+=total*(scale//(len(arms)*n))
                        flag |= h>=4
                rich+=flag
                val+=prev*a
                prev+=a
            outcomes[0]+=val>=obs
            outcomes[1]+=rich>=2
            outcomes[2]+=val>cut or (val==cut and rng.random()<result['tie_rejection'])
        expected = [result['tail'][alt],result['rich'][alt],result['optimal_power'] if alt else .05]
        assert all(abs(n/10000-p)<.02 for n,p in zip(outcomes,expected))
        sims.append(outcomes)
    return sims


if __name__=='__main__':
    start = perf_counter()
    tests = tiny()
    data = blocks(load())
    if len(data)>=2:
        scale,tables,obs = prepare(data)
        result,_,cut = envelope(tables,obs,comb(len(data),2)*scale**2)
        print(result,flush=True)
        result['sim'] = check(data,scale,result,obs,cut)
    else:
        result = dict(obstruction=True)
    result.update(tiny=tests,blocks=[[i,len(x),total,len(arms)] for i,x,left,total,arms in data],
                  seconds=perf_counter()-start)
    save('histogram.json',result)
    print(result)

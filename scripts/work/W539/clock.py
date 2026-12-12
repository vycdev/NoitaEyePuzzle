"""Do folded readers admit a common choice of reading direction?"""
from fold import folded
from period import word
from screen import LENGTHS, MENU, OUT, eyes, it, json, piles, rng, solve, time, verify
import subprocess


def equations(ds,period=None):
    for r,_,i,t,j in ds:
        if j>=0 and r!=41:
            yield min(r,82-r),42+(t%period if period else t),int(r>41)


def conflict(rows):
    # Parity union-find. Report index of first inconsistent equation.
    parent = {}
    delta = {}

    def root(x):
        bit = 0
        while x in parent:
            bit ^= delta[x]
            x = parent[x]
        return x,bit

    for j,(a,b,c) in enumerate(rows):
        i,x = root(a)
        h,y = root(b)
        if i==h:
            if x^y!=c:
                return j
        else:
            parent[i] = h
            delta[i] = x^y^c
    return None


def replay(rows):
    graph = {}
    for a,b,c in rows:
        graph.setdefault(a,[]).append((b,c))
        graph.setdefault(b,[]).append((a,c))
    values = {}
    for source in graph:
        if source in values:
            continue
        values[source] = 0
        stack = [source]
        while stack:
            a = stack.pop()
            for b,c in graph[a]:
                v = values[a]^c
                if b not in values:
                    values[b] = v
                    stack.append(b)
                elif values[b]!=v:
                    return False
    return True


def test(rows):
    j = conflict(rows)
    assert (j is None)==replay(rows)
    if j is not None:
        assert replay(rows[:j]) and not replay(rows[:j+1])
    return j


def controls():
    count = 0
    for system in it.product(range(4),repeat=6):
        rows = [(i//3,2+i%3,v) for i,mask in enumerate(system) for v in range(2) if mask>>v&1]
        ok = any(all(y[a]^y[b]==c for a,b,c in rows) for y in it.product(range(2),repeat=5))
        assert (test(rows) is None)==ok
        count += 1
    pos = []
    for k in (27,30):
        for i,w in enumerate(MENU):
            rand = rng('clock-'+str(k),i)
            # Distinct distances, with a known orientation per distance.
            bank = {d:rand.randrange(2) for d in rand.sample(range(41),k)}
            clock = [rand.randrange(2) for _ in w]
            sites = [[82-d if v^c else d for d,v in bank.items()] for c in clock]
            deck = list(range(83))
            rand.shuffle(deck)
            a,b = sites[0][0],deck.index(66)
            deck[a],deck[b] = deck[b],deck[a]
            x = []
            for n in LENGTHS:
                row = []
                state = deck.copy()
                for t in range(n):
                    h = t%len(w)
                    j = rand.choice(sites[h]) if t else a
                    while t and state[j]==row[-1]:
                        j = rand.choice(sites[h])
                    row.append(state.pop(j))
                    state.insert(0 if w[h]=='F' else 82,row[-1])
                x.append(row)
            ds = piles(x,w)
            for period in (None,len(w)):
                eq = list(equations(ds,period))
                assert all(bank[d]^clock[(t-42)%len(w)]==v for d,t,v in eq)
                assert test(eq) is None
            pos.append([k,w,len(eq)])
    return count,pos


def main():
    start = time.perf_counter()
    tiny,positive = controls()
    x = eyes()
    data = [len(x),24,4]
    for row in x:
        data.extend([len(row),*row])
    proc = subprocess.run(['generated/work_W539/clock'],input=' '.join(map(str,data))+'\n',
                          text=True,capture_output=True,check=True)
    records = []
    for line in proc.stdout.splitlines():
        p,u,mask,full = map(int,line.split())
        w = word(p,u)
        ds = piles(x,w)
        rows = folded(ds,83)
        sol = solve(rows)
        verify(rows,sol)
        assert sol['returns']==bin(mask).count('1')==30
        assert sol['complete']==full
        js = [test(list(equations(ds,period))) for period in (None,p)] if full<=30 else []
        records.append([w,full,js])
    summary = []
    for p in range(19,25):
        cases = [(d,j) for w,d,j in records if len(w)==p]
        summary.append([p,len(cases),sum(d==30 for d,j in cases),
                        *[sum(j[h] is None for d,j in cases if d==30) for h in range(2)]])
    print(summary)
    (OUT/'clock.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
                   tiny=tiny,positive=positive,summary=summary,records=records))+'\n')


if __name__=='__main__':
    main()

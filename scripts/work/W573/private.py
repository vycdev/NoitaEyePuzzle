"""Private machine capacity by minimal depth banks."""
from screen573 import old, trace, it, time, json, OUT, Counter, random

pop = old.pop

def minimal(masks):
    keep = []
    for m in sorted(set(masks),key=pop):
        if not any(k&m==k for k in keep):
            keep.append(m)
    return keep


def catalogue(packet):
    tables = []
    for table in old.TABLES:
        tables.append([[old.reduce_rows(trace(row,table,s,i,83,True)[0])
                        for s in range(2)] for i,row in enumerate(packet)])
    return tables


def options(tables):
    out = []
    for p in range(len(tables[0])):
        raw = {}
        for j,t in enumerate(tables):
            for s,(m,gaps) in enumerate(t[p]):
                raw.setdefault((m,tuple(b for h,b in gaps)),(j,s))
        out.append(raw)
    return out


def completions(m,g):
    if not g:
        yield m
    elif m&g[0]:
        yield from completions(m,g[1:])
    else:
        bits = g[0]
        while bits:
            yield from completions(m|(bits&-bits),g[1:])
            bits &= bits-1


def panels(mask):
    return [i for i in range(9) if mask>>i&1]


def shared(tables):
    # All starts, all subsets in one tree per table.
    result = [[43,None] for i in range(512)]
    for j,parts in enumerate(tables):
        def tree(p,idx,bank,extra,states):
            if p==9:
                for h,b in sorted(extra):
                    if not bank&b:
                        bank |= 1<<h
                if pop(bank)<result[idx][0]:
                    result[idx]=[pop(bank),(bank,j,states)]
                return
            tree(p+1,idx,bank,extra,states)
            for s,(m,g) in enumerate(parts[p]):
                tree(p+1,idx|(1<<p),bank|m,extra+g,states|(s<<p))
        tree(0,0,0,[],0)
    return result


def join(groups, bound):
    # Expand fixed order, keeping the antichain of reachable banks.
    banks = [0]
    for opt in sorted(groups,key=lambda g:-min(map(pop,g))):
        nexts = {m|k for k in banks for m in opt if pop(m|k)<bound}
        assert len(nexts)<2000000
        if not nexts:
            return None
        banks = minimal(nexts)
    return banks[0]


def extend(groups, bound):
    # Independent implicit search on unexpanded interval requirements.
    best = None
    def dfs(bank,pending):
        nonlocal best,bound
        if pop(bank)>=bound:
            return
        branches = None
        for opt in pending:
            if any(m&bank==m and all(b&bank for b in g) for m,g in opt):
                continue
            candidates = set()
            for m,g in opt:
                if pop(m|bank)>=bound:
                    continue
                gaps = [b for b in g if not bank&b]
                if m&bank!=m:
                    candidates.add(bank|m)
                elif gaps:
                    b = min(gaps,key=pop)
                    while b:
                        candidates.add(bank|(b&-b))
                        b &= b-1
            if not candidates:
                return
            if branches is None or len(candidates)<len(branches):
                branches = candidates
        if branches is None:
            best,bound = bank,pop(bank)
        else:
            for new in sorted(branches,key=pop):
                dfs(new,pending)
    dfs(0,groups)
    return best


def tests():
    r = random.Random(57301)
    for i in range(48):
        opts = [[(r.randrange(256),[r.randrange(1,256) for _ in range(2)])
                 for j in range(4)] for p in range(3)]
        groups = [minimal(v for m,g in opt for v in completions(m,g)) for opt in opts]
        brute = min(pop(x|y|z) for x,y,z in it.product(*groups))
        assert brute==pop(join(groups,9))==pop(extend(opts,9))
    for i in range(4):
        packet,sites,table,starts,bank = old.plant(i)
        groups = []
        for p,(row,s) in enumerate(zip(packet,starts)):
            a = old.reduce_rows(trace(row,table,s,p,83,True)[0])
            groups.append([(a[0],[b for h,b in a[1]])])
        expanded = [minimal(completions(*g[0])) for g in groups]
        cap = len({min(j,82-j) for j in bank})
        assert pop(join(expanded,cap+1))==pop(extend(groups,cap+1))


def run():
    begin = time.monotonic()
    tests()
    packet = old.w539.eyes()
    tables = catalogue(packet)
    raw = options(tables)
    common = shared(tables)
    print('shared',time.monotonic()-begin,flush=True)
    records = {}
    for full in [False,True]:
        opts = [dict(( (m,g if full else ()),v) for (m,g),v in d.items()) for d in raw]
        expanded = [minimal(x for m,g in d for x in completions(m,g)) for d in opts]
        start = time.monotonic()
        for idx in range(1,512):
            group = panels(idx)
            bound,(bank,j,states) = common[idx]
            k = join([expanded[p] for p in group],bound)
            if k is None:
                k = bank
            records.setdefault(idx,[bound,bank,j,states]).extend([pop(k),k])
            assert time.monotonic()-start<300
        print('join',full,time.monotonic()-start,flush=True)
        start = time.monotonic()
        for idx,rec in records.items():
            group = panels(idx)
            cost,k = rec[-2:]
            assert extend([opts[p] for p in group],cost) is None
            if full:
                rec.append([next(v for (m,g),v in opts[p].items()
                                 if k&m==m and all(k&b for b in g)) for p in group])
            assert time.monotonic()-start<300
        print('checked',full,time.monotonic()-start,flush=True)
    print(records[511])
    for col in [0,4,6]:
        for cap in [27,30]:
            bad = [i for i,rec in records.items() if rec[col]>cap]
            print(col,cap,Counter(map(pop,bad)),panels(min(bad,key=pop)) if bad else '-')
    (OUT/'private.json').write_text(json.dumps(dict(seconds=time.monotonic()-begin,
                                        records=records))+'\n')


if __name__=='__main__':
    run()

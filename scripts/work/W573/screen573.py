"""Run from repository root with python3 -B."""
import itertools as it
import json
import random
import sys
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, 'scripts/work/W553')
import main as old
import fold

OUT = Path('results/work/W573')
TMP = Path('generated/work_W573')


def trace(row, table, state, p, n, folded):
    records, word = old.scan(row, table, state, p, n)
    physical, updates = old.replay(row, table, state, p, n)
    assert records == physical and updates == word
    if not folded:
        return records, physical
    projected = fold.folded(records, n)
    literal = []
    for a,b,i,t,h in physical:
        allowed = {min(j,n-1-j) for j in range(a,b+1)}
        lo,hi = min(allowed),max(allowed)
        assert allowed == set(range(lo,hi+1))
        literal.append((lo,hi,i,t,h))
    assert projected == literal
    return projected, literal


def certificate(packet, table, starts, n=83, folded=True):
    rows = []
    for i,(row,s) in enumerate(zip(packet,starts)):
        rows.extend(trace(row,table,s,i,n,folded)[0])
    right = -1
    lower = []
    for item in sorted(rows, key=lambda x:(x[1],-x[0],x[2:])):
        if item[0] > right:
            lower.append(item)
            right = item[1]
    bank = [x[1] for x in lower]
    assert all(x[1]<y[0] for x,y in zip(lower,lower[1:]))
    assert len(bank)==old.score([old.reduce_rows(rows)])[1]
    walks = []
    for row,s in zip(packet,starts):
        # Keep unseen cards anonymous, even for the capacity witness.
        deck = [None]*n
        sites = []
        for g in row:
            seen = g in deck
            pos = next(j for j,x in enumerate(deck)
                       if x==(g if seen else None) and
                       (min(j,n-1-j) if folded else j) in bank)
            end,s = divmod(table[s*2+seen],2)
            deck.pop(pos)
            deck.insert(n-1 if end else 0,g)
            sites.append(('B' if folded and 2*pos>n-1 else 'F')+
                         str(min(pos,n-1-pos) if folded else pos))
        walks.append(' '.join(sites))
    return dict(table=table,starts=starts,bank=bank,lower=lower,reads=walks)


def physical(row, table, start, n, bank):
    sites = set(bank) | {n-1-i for i in bank}

    @lru_cache(None)
    def visit(t, deck, state):
        if t==len(row):
            return True
        g = row[t]
        repeated = g in deck
        action = table[state*2+repeated]
        for j in sites:
            if deck[j] != (g if repeated else None):
                continue
            rest = deck[:j]+deck[j+1:]
            after = (g,)+rest if action<2 else rest+(g,)
            if visit(t+1,after,action%2):
                return True
        return False

    return visit(0,(None,)*n,start)


def controls():
    rand = random.Random(573)
    checks = {}
    for n in [*range(3,10),83]:
        count = passed = 0
        costs = []
        m = (n+1)//2
        for i in range(24):
            table = old.TABLES[255*i] if i<2 else rand.choice(old.TABLES)
            size = (27,30)[i%2] if n==83 else rand.randint(1,m)
            bank = sorted(rand.sample(range(m),size))
            lengths = old.w539.LENGTHS if n==83 else [3*n+i%4]
            starts = [rand.randrange(2) for _ in lengths]
            packet, rows = [], []
            for p,(s,length) in enumerate(zip(starts,lengths)):
                deck = list(range(n))
                rand.shuffle(deck)
                row, reads = [], []
                for t in range(length):
                    d = rand.choice(bank)
                    j = rand.choice([d,n-1-d])
                    if not t and n==83:
                        k = deck.index(66)
                        deck[j],deck[k] = deck[k],deck[j]
                    g = deck.pop(j)
                    move = table[2*s+(g in row)]
                    s = move%2
                    deck.insert(0 if move<2 else len(deck),g)
                    row.append(g)
                    reads.append(d)
                packet.append(row)
                demands = trace(row,table,starts[p],p,n,True)[0]
                assert all(a<=d<=b for d,(a,b,*_) in zip(reads,demands))
                rows.extend(demands)
            cost = len(certificate(packet,table,starts,n)['bank'])
            costs.append(cost)
            assert cost<=size
            if n==83:
                continue
            best = n
            for mask in range(1<<m):
                chosen = [j for j in range(m) if mask>>j&1]
                predicted = all(any(l<=d<=h for d in chosen) for l,h,*_ in rows)
                assert physical(row,table,starts[0],n,chosen)==predicted
                count += 1
                if predicted:
                    passed += 1
                    best = min(best,len(chosen))
            assert best==cost
        checks[n] = dict(subsets=count,feasible=passed,costs=costs)
    return checks


def screen(packet, folded):
    hist = Counter()
    best = None
    minima = []
    for table in old.TABLES:
        parts = []
        for p,row in enumerate(packet):
            pair = []
            for s in range(2):
                a,b = trace(row,table,s,p,83,folded)
                pair.append((old.reduce_rows(a),old.reverse_rows(b)))
            parts.append(pair)
        local = []
        for starts,settings in zip(old.STARTS,it.product(*parts)):
            x,y = zip(*settings)
            r,c = old.score(x)
            assert (r,c)==old.reverse(y)
            hist[r,c]+=1
            local.append(c)
            if best is None or c<best[0]:
                best = c,table,starts
        minima.append(min(local))
    assert sum(hist.values())==131072
    c,table,starts = best
    cert = certificate(packet,table,starts,folded=folded)
    assert c==len(cert['bank']) and (folded or c==59)
    return dict(histogram=[[r,k,v] for (r,k),v in sorted(hist.items())],
                minimum=c,per_table=minima,witness=cert)


if __name__=='__main__':
    begin = time.monotonic()
    report = dict(controls=controls())
    packet = old.w539.eyes()
    report['control_input_seconds'] = time.monotonic()-begin
    for name in ['absolute','folded']:
        start = time.monotonic()
        result = screen(packet,name=='folded')
        result['seconds'] = time.monotonic()-start
        report[name] = result
        print(name,result['minimum'],result['seconds'], result['histogram'][:10],flush=True)
    (OUT/'screen.json').write_text(json.dumps(report,indent=1)+'\n')

"""Minimum exceptions to the cyclic word. No choices returned."""
from functools import lru_cache
from itertools import product
import json
from time import monotonic

from bounds import SUPPORT, interval
from facing import PUNCT
import audit
import trial as t

INF = 5000


def penalties(base, count_marks):
    result = []
    for key in t.KEY:
        row = []
        for v in range(83):
            choices = []
            for shift in set(t.KEY):
                plain = (v-shift)%83
                if plain in base | PUNCT:
                    choices.append(int(plain in PUNCT) if count_marks else int(key!=shift))
            row.append(min(choices,default=INF))
        result.append(row)
    return result


def forward(row, costs, phase, fb):
    states = {(0,0):0}
    n = len(row)
    for j in range(n):
        after = {}
        for (l,p),d in states.items():
            for new_l,x in [(l+1,row[l]),(l,row[n-j+l-1])]:
                inc = 0 if fb and not j else costs[(phase+j)%8][(x-p)%83]
                key = new_l,x if fb else 0
                after[key] = min(after.get(key,INF),d+inc)
        states = after
    return min(states.values())


def reverse(row, base, count_marks, phase, fb):
    normal = {(v+k)%83 for v in base for k in audit.K}
    any_char = normal | {(v+k)%83 for v in PUNCT for k in audit.K}
    n = len(row)

    @lru_cache(None)
    def visit(i,j,left):
        if i==j:
            return 0
        used = n-j+i
        prev = (row[i-1] if left else row[j]) if fb and used else 0

        def edge(v):
            if fb and not used:
                return 0
            d = (v-prev)%83
            if d not in any_char:
                return INF
            if count_marks:
                return int(d not in normal)
            return int((d-audit.K[(phase+used)%8])%83 not in base|PUNCT)

        return min(INF,edge(row[i])+visit(i+1,j,True),edge(row[j-1])+visit(i,j-1,False))

    value = visit(0,n,True)
    visit.cache_clear()
    return value


def main():
    before = monotonic()
    packet,_ = audit.read()
    shapes = [list(map(len,p)) for p in packet]
    results = {}
    checks = 0
    for base in SUPPORT:
        table = []
        for marks in (False,True):
            costs = penalties(base,marks)
            # One no-feedback emission forces a specific kind of exception.
            witnesses = [v for v in range(83) if costs[0][v] == 1]
            assert witnesses
            for v in witnesses:
                assert forward([v],costs,0,False)==reverse([v],base,marks,0,False)==1
            for plant in list(t.plants())[:2]:
                for side,fb in product('LR',(False,True)):
                    offset = 0
                    for lengths in shapes:
                        enc = t.encode(plant[offset:offset+sum(lengths)],lengths,(side,False,fb))
                        offset += len(enc)
                        start = 0
                        for n in lengths:
                            assert forward(enc[start:start+n],costs,start%8,fb)==0
                            start += n
                            checks += 1
            records = []
            for panel in packet:
                cells = []
                for row in panel:
                    best = INF
                    for phase,fb in product(range(1 if marks else 8),(False,True)):
                        v = forward(row,costs,phase,fb)
                        assert v == reverse(row,base,marks,phase,fb)
                        if not marks:
                            ordinary = interval(row,base|PUNCT,phase,fb)
                            assert (v==0)==(ordinary==0) and v>=ordinary
                        best = min(best,v)
                    assert best<INF
                    cells.append(best)
                records.append(cells)
            print(len(base),marks,sum(map(sum,records)),[sum(x) for x in records],flush=True)
            table.append(records)
        results[len(base)] = dict(deviations=table[0],punctuation=table[1])
    results.update(seconds=monotonic()-before,plant_checks=checks)
    print(checks,results['seconds'])
    (t.OUT/'clock_cost.json').write_text(json.dumps(results,indent=1)+'\n')


if __name__ == '__main__':
    main()

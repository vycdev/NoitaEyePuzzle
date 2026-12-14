"""Standalone SD checker. Standard library only, no search code.

python3 -B scripts/work/W726/verify_cover.py
"""
from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import re
import copy


def inputs():
    names = ['E1','W1','E2','W2','E3','W3','E4','W4','E5']
    board = {}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            i = names.index(r['message'][0].upper()+r['message'][-1])
            board[i,int(r['index'])] = int(r['digits_base5'],5)
    tail = [board[i,0] for i in range(9)]
    assert len(set(tail))==9 and all(board[i,2]==5 for i in range(9))
    raw = set()
    for line in Path('notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md').read_text().splitlines():
        if line.startswith('| P') and '[' in line:
            a,b = re.findall(r'([EW]\d) \[(\d+),(\d+)\)',line)
            for u,v in zip(range(int(a[1]),int(a[2])),range(int(b[1]),int(b[2]))):
                raw.add(((names.index(a[0]),u+1),(names.index(b[0]),v+1)))
    trimmed = json.loads(Path('results/schedprice_2027_20261128/TIES.json').read_text())['trim_edges']
    repaired = {((i,t+1),(j,u+1)) for (i,t),(j,u) in trimmed}
    assert len(raw)==365 and len(repaired)==246 and repaired<raw
    return board,tail,raw,repaired


def check(rec,board,tail,pairs):
    # Reconstruct the equivalence classes solely from ordinary copy links.
    d = rec['d']
    closure = {p:{p} for e in pairs for p in e}
    for a,b in pairs:
        both = closure[a]|closure[b]
        for x in both:
            closure[x] = both
    for (i,t),(j,u) in rec['rows']:
        assert min(t,u)>=d+3
        assert all((j,u-h) in closure[i,t-h] for h in range(d+1))

    # From y(g|p) = pos(g) - [p before g]. The tail comes from c0.
    # Keep one signed Boolean for p<g by numeric name.
    def before(term,a,b,q):
        assert a!=b and a not in tail and b not in tail
        if a<b:
            term[a,b] += q
        else:
            term[b,a] -= q
            term['constant'] += q

    def build(weights):
        times = Counter()
        free = Counter()
        form = Counter()
        assert len(weights)==len(rec['rows'])
        for pair,mult in zip(rec['rows'],weights):
            assert type(mult) is int
            for (p,t),q in zip(pair,[mult,-mult]):
                times[t] += q
                x,y = board[p,t],board[p,t-1]
                if x in tail:
                    j = tail.index(x)
                    form['constant'] += q*(74+j-(y not in tail or tail.index(y)<j))
                else:
                    free[x] += q
                    if y not in tail:
                        before(form,y,x,-q)
        assert not any(times.values()) and not any(free.values())
        return form

    forms = list(map(build,rec['basis']))
    possible = []
    for form in forms:
        base = form.pop('constant',0)
        lower = base+sum(min(x,0) for x in form.values())
        upper = base+sum(max(x,0) for x in form.values())
        possible.append([x for x in range(lower,upper+1) if x%2==x%41==0])
        form['constant'] = base
    pool = set(product(*possible))
    assert len(pool)==rec['total'] and pool
    for witness in rec['proofs']:
        w = witness['weights']
        assert len(w)==len(forms) and all(type(a) is int for a in w)
        # Recombine directly on the original rows. Add nonnegative multiples
        # of (cycle sum - 1), which cannot decrease any admissible value.
        combined = build([sum(x*y for x,y in zip(w,col)) for col in zip(*rec['basis'])])
        for path,cost in witness['cycles']:
            assert len(set(path))==len(path)>=3 and type(cost) is int and cost>0
            assert all(x in range(83) and x not in tail for x in path)
            for j,u in enumerate(path):
                before(combined,path[j-1],u,cost)
            combined['constant'] -= cost
        maximum = combined.pop('constant',0)+sum(x for x in combined.values() if x>0)
        pool = {vec for vec in pool if sum(x*y for x,y in zip(w,vec))<=maximum}
    assert not pool
    return len(forms),rec['total'],len(rec['proofs'])


def main():
    board,tail,raw,repair = inputs()
    certs = json.loads(Path('results/work/W726/cover.json').read_text())['results']
    for label,edges,d in [('raw14',raw,14),('repair5',repair,5)]:
        rec = certs[label]
        assert rec['d']==d
        print(label,check(rec,board,tail,edges))
        for kind in ('empty','wrong_weight','wrong_pair','missing_case'):
            bad = copy.deepcopy(rec)
            if kind=='empty':
                bad['proofs'] = []
            elif kind=='wrong_weight':
                bad['basis'][0][0] += 1
            elif kind=='wrong_pair':
                bad['rows'][0][0][1] = 3
            else:
                bad['proofs'].pop()
            try:
                check(bad,board,tail,edges)
            except (AssertionError,KeyError):
                continue
            raise AssertionError('mutant accepted: '+kind)
    print('8 mutations rejected')


if __name__=='__main__':
    main()

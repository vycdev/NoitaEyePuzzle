"""Third, standalone check of the headline bounds, including omissions.

Uses only the Python standard library. Run with python3 -B from repo root.
"""
import csv
from collections import Counter,defaultdict
from itertools import combinations
import json
from pathlib import Path
import re
from verify_cover import inputs,check

OUT = Path('results/work/W726')
PANELS = ['E1','W1','E2','W2','E3','W3','E4','W4','E5']


def passages():
    groups = {}
    for line in Path('notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md').read_text().splitlines():
        if line.startswith('| P') and '[' in line:
            a,b = re.findall(r'([EW]\d) \[(\d+),(\d+)\)',line)
            i = int(line.split('|')[1].strip()[1:])
            groups[i] = {((PANELS.index(a[0]),u+1),(PANELS.index(b[0]),v+1))
                         for u,v in zip(range(int(a[1]),int(a[2])),range(int(b[1]),int(b[2])))}
    assert sorted(groups)==list(range(1,19))
    groups[19] = {((0,c),(1,c)) for c in [*range(29,33),*range(37,50)]}
    return groups


def labels(edges):
    # Connected components by iterative label propagation.
    names = {a:a for e in edges for a in e}
    while True:
        before = names.copy()
        for a,b in edges:
            names[a] = names[b] = min(names[a],names[b])
        if names==before:
            return names


def valid(names,d,a,b):
    (p,t),(q,u) = a,b
    return all(names.get((p,t-j),-1)==names.get((q,u-j),-2) for j in range(d+1))


def rank_streams(board,tail):
    deck = list(range(83))
    for j in range(1,83):
        i = 83-j
        s = 234899046*pow(16807,j,2147483647)%2147483647
        a = (2*s*i+2147483647)//4294967294
        deck[a],deck[i] = deck[i],deck[a]
        if j not in (9,82):
            continue
        assert deck[74:]==tail
        for rule in ['SD.c1','SD.c3','M.F2U0','M.F2U1','M.F3U0','M.F3U1']:
            data = {}
            z = 3 if 'F2' in rule or 'c3' in rule else 1
            for i in range(9):
                current = deck[:]
                if z==3:
                    p = current.index(5)
                    current[0],current[p] = 5,current[0]
                for c in range(z,137):
                    if (i,c) not in board:
                        break
                    x = board[i,c]
                    if rule.startswith('SD'):
                        old = deck[0] if c==1 else board[i,c-1]
                        data[i,c] = sum(v!=old for v in deck[:deck.index(x)])
                    else:
                        p = current.index(x)
                        assert p!=0
                        data[i,c] = p-1
                        current[0],current[p] = x,current[0]
                        if rule.endswith('1'):
                            current = current[:1]+current[1+p:]+current[1:1+p]
            yield ('D9.' if j==9 else 'D.')+rule,data


def fixed(board,tail,groups):
    ranks = dict(rank_streams(board,tail))
    def loc(text):
        p,c = text.split('.')
        return PANELS.index(p),int(c)
    n = 0
    with (OUT/'extended.tsv').open() as f:
        for record in csv.DictReader(f,delimiter='\t'):
            d = int(record['first'])-1
            if d<0:
                continue
            g = record['set']
            keys = list({'A':range(1,6),'B':range(6,18),'H':range(1,19),'R':[]}[g[0]])
            if 'R' in g:
                keys.append(19)
            cl = labels(set().union(*(groups[i] for i in keys)))
            y = ranks[record['trace']]
            res = 0
            clocks = Counter()
            for word in record['cycle'].split():
                a,b = map(loc,word.split('-'))
                assert valid(cl,d,a,b)
                res += y[a]-y[b]
                clocks[a[1]] += 1
                clocks[b[1]] -= 1
            assert res%82==int(record['residual'])!=0
            assert record['k']=='C' or not any(clocks.values())
            n += 1
    print('Fixed last failures',n)
    for k in (3,29):
        aliases = [(a,b) for a,b in combinations(ranks,2)
                   if all(ranks[a][v]==ranks[b][v] for v in board if v[1]>=k)]
        print('Rank aliases from c',k,aliases)


def forced(rows,prime):
    # Maintain a fully reduced sparse basis. RHS is at -1.
    basis = {}
    def axpy(x,y,a):
        for j,c in y.items():
            f = (x.get(j,0)+a*c)%prime
            if f:
                x[j] = f
            else:
                x.pop(j,None)
    for coeff in rows:
        row = {k:v%prime for k,v in coeff.items() if v%prime}
        for k in list(row):
            if k in basis:
                axpy(row,basis[k],-row[k])
        if not row:
            continue
        if set(row)=={-1}:
            return None
        k = min(j for j in row if j!=-1)
        inv = pow(row[k],-1,prime)
        row = {j:x*inv%prime for j,x in row.items()}
        for z in basis.values():
            if k in z:
                axpy(z,row,-z[k])
        basis[k] = row
    same = defaultdict(list)
    for k in range(83):
        if k==5:
            continue
        unit = {k:1}
        if k in basis:
            axpy(unit,basis[k],-1)
        same[tuple(sorted(unit.items()))].append(k)
    return list(e for g in same.values() for e in combinations(g,2))


def slots(board):
    # Use a physical list with the glyphs in symbolic order immediately
    # after c2. Swap-to-top carries the old top into the queried slot.
    origins = {}
    for i in range(9):
        physical = [5]+[x for x in range(83) if x!=5]
        start = list(physical)
        for t in range(3,137):
            if (i,t) not in board:
                break
            j = physical.index(board[i,t])
            origins[i,t] = start[j]
            physical[0],physical[j] = physical[j],physical[0]
    return origins


def machine(tail,origins,edges,d,rot,clock=True):
    rows = [{x:1,-1:i} for i,x in enumerate(tail,74)]
    cl = labels(edges)
    by = defaultdict(list)
    for e in cl:
        by[cl[e]].append(e)
    for g in by.values():
        for a,b in combinations(g,2):
            if not valid(cl,d,a,b):
                continue
            r = Counter()
            for (p,t),q in [(a,1),(b,-1)]:
                r[origins[p,t]] += q
                if rot:
                    r[origins[p,t-1]] -= q
                if clock:
                    r[200+t] -= q
            rows.append(r)
    equal = forced(rows,41)
    if equal is None:
        return
    rows.extend({i:1,j:1,-1:1} for i,j in equal)
    assert forced(rows,2) is None


def main():
    board,tail,raw,repair = inputs()
    tab = passages()
    assert set().union(*(tab[i] for i in range(1,19)))==raw
    fixed(board,tail,tab)
    orig = slots(board)
    for edges,depths in [(raw,[16,15]),(repair,[7,6])]:
        for rot,d in enumerate(depths):
            machine(tail,orig,edges,d,rot)
    for rot in (0,1):
        machine(tail,orig,raw,42,rot,False)
    print('M headline contradictions',6)
    ans = json.loads((OUT/'omissions.json').read_text())['answers']
    all_drops = {drop for j in (1,2) for drop in combinations(range(1,19),j)}
    assert len(ans)==171 and {tuple(x['drop']) for x in ans}==all_drops
    for r in ans:
        assert r['U0']==r['U1']==r['SD']==4
        pairs = set().union(*(v for i,v in tab.items() if i not in r['drop']))
        pf = json.loads((OUT/('omission-%d.json'%r['proof'])).read_text())
        assert pf['d']==4
        check(pf,board,tail,pairs)
        for rot in (0,1):
            machine(tail,orig,pairs,4,rot)
    print('Any-head d=4, independently verified drops',len(ans))


if __name__=='__main__':
    main()

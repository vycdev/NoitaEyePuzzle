"""CSV digit replay with pair constraints, direct ordinal audit."""
import csv
from itertools import groupby,combinations,permutations,product
from list_test import ROOT,NOUNS,lines,ORDERS,code


def raw():
    rows = {}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for r in csv.DictReader(f):
            v = rows.setdefault(r['message'],[])
            assert len(v)==int(r['index'])
            v.append(int(r['digits_base5'],5))
    abc = sorted({c for v in rows.values() for c in v[1:]})
    return tuple(bytes(abc.index(z) for z in rows[s+str(j)][1:])
                 for j in range(1,6) for s in ('east','west') if j<5 or s=='east')


def spell(w,m,o):
    phrases = ['ONE IN THE ','ONE IN THE ','ONE ON THE ','ONE UNDER THE ']
    ans = []
    for r,k in enumerate(o):
        phrase = (phrases[k]+w[k]).replace(' ','')
        if not m[0]:
            phrase = phrase[3:]
        if m[1]:
            phrase = phrase.replace('THE','@',1)
        ans.append([r]+[(x,i%2) for x,g in groupby(phrase) for i,_ in enumerate(g)])
    return ans


def pairs(t):
    return [(a,b) for a,b in combinations(range(len(t)),2) if t[a]==t[b]]


def independent(p,w):
    # Reject by a necessary equality, then compare every pair.
    found = []
    starts = {}
    for m in product([0,1],repeat=2):
        for i,o in enumerate(permutations(range(4))):
            parts = spell(w,m,o)
            t = sum(parts,[])
            n = len(t)
            eq = pairs(t)
            a,b = eq[0]
            key = n,a,b
            if key not in starts:
                starts[key] = [(j,s) for j,x in enumerate(p) for s in range(1,len(x)-n+1)
                               if x[s+a]==x[s+b]]
            for j,s in starts[key]:
                x = p[j]
                if all(x[s+u]==x[s+v] for u,v in eq) and pairs(x[s:s+n])==eq:
                    found.append((m,i,0,j,s))
            # The first equal pair may cross lines. Map both endpoints.
            offsets = [(k,h) for k,z in enumerate(parts) for h in range(len(z))]
            k,u = offsets[a]
            l,v = offsets[b]
            for j in range(6):
                for s in range(1,14):
                    if p[j+k][s+u]!=p[j+l][s+v]:
                        continue
                    seq = [p[j+r][s+h] for r,h in offsets]
                    if all(seq[r]==seq[h] for r,h in eq) and pairs(seq)==eq:
                        found.append((m,i,1,j,s))
    return sorted(found)


def diagnose(p):
    rows = []
    for m in product([0,1],repeat=2):
        for i,o in enumerate(ORDERS):
            parts = spell(NOUNS,m,o)
            t = sum(parts,[])
            assert code(t)==code(''.join(lines(NOUNS,m,o)))
            for d in (0,1):
                row = dict(mode=m,order=i,split=d,n=len(t),trials=0,early=0,distinct=0,
                           exclusive=0,letters=0,forward=0,hits=0)
                for j in range(6 if d else 9):
                    for s in range(1,14 if d else len(p[j])-len(t)+1):
                        z = b''.join(p[j+k][s:s+len(v)] for k,v in enumerate(parts)) if d else p[j][s:s+len(t)]
                        ids = [r for r,x in enumerate(t) if type(x)==int]
                        marks = {z[r] for r in ids}
                        letters = [(x,y) for x,y in zip(t,z) if type(x)!=int]
                        pure = len(marks)==4 and all(y not in marks for x,y in letters)
                        assert pure==all(z[r]!=z[b] for r in ids for b in range(len(t)) if r!=b)
                        rel = set(letters)
                        forward = len(rel)==len({x for x,y in rel})
                        bij = forward and len(rel)==len({y for x,y in rel})
                        row['trials']+=1
                        row['early']+=s<=13
                        row['distinct']+=len(marks)==4
                        row['exclusive']+=pure
                        row['letters']+=bij
                        row['forward']+=forward
                        row['hits']+=pure and bij
                rows.append(row)
    return rows

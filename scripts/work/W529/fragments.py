"""Orbit-fragment upper bounds. Credit every crossing trigram even when impossible."""
import itertools
import json
import math
import time
from test import OUT, ABC, A, B, verse, scatter
from windows import training,counts
from bounds import ALLOWED
from restart import hungarian

def internals(row,d,word,grams):
    g = math.gcd(len(row),d)
    size = len(row)//g
    def normal(c):
        return c.upper() if c.isalpha() else ' ' if c in ALLOWED[54] else '#'
    convert = [normal(c) for c in ABC]
    values = [[0]*(size+1) for _ in range(g)]
    # Any fragment length l can start at any orbit cell and phase.
    # Record best score for every prefix length in one traversal.
    for step,sgn,direction in itertools.product([1,-1],repeat=3):
        v = [sgn*ABC.index(c) for c in word[::direction]]
        for j in range(len(row)):
            x = [row[(j+t*step*d)%len(row)] for t in range(size)]
            best = values[j%g]
            for p in range(len(v)):
                s = ''.join(convert[(a-b)%83] for a,b in zip(x,(v*(size//len(v)+2))[p:]))
                score = 0
                for l in range(3,size+1):
                    score += s[l-3:l] in grams
                    if score>best[l]:
                        best[l] = score
    return values

def bound(values,w):
    g,size = len(values),len(values[0])-1
    best = 0
    for start in range(min(size,g*size-w+1)):
        lengths = [min(w,size-start)]
        while sum(lengths)<w:
            lengths.append(min(size,w-sum(lengths)))
        bonus = w-2-sum(max(0,l-2) for l in lengths)
        mat = [[size-v[l] for v in values] for l in lengths]
        mat += [[size]*g]*(g-len(lengths))
        total = size*g-hungarian(mat)
        partial = [l for l in lengths if l!=size]
        full = lengths.count(size)
        alt = max(sum(values[i][l] for i,l in zip(order,partial))+
                  sum(sorted((values[i][size] for i in range(g) if i not in order),
                             reverse=True)[:full])
                  for order in itertools.permutations(range(g),len(partial)))
        assert alt==total
        if g<=5:
            assert total==max(sum(values[i][l] for i,l in zip(perm,lengths))
                              for perm in itertools.permutations(range(g),len(lengths)))
        best = max(best,total+bonus)
    return best

def brute(row,d,word,grams,w):
    g = math.gcd(len(row),d)
    size = len(row)//g
    choices = []
    for r in range(g):
        candidates = set()
        for start in range(r,len(row),g):
            for sign,step,way in itertools.product([1,-1],repeat=3):
                for p in range(len(word)):
                    s = ''.join(ABC[(row[(start+t*d*step)%len(row)]-
                                 sign*ABC.index(word[(p+t*way)%len(word)]))%83] for t in range(size))
                    s = ''.join(c.upper() if c.isalpha() else ' ' if c in ALLOWED[54] else '#' for c in s)
                    candidates.add(tuple(s[i:i+3] in grams for i in range(size-2)))
        choices.append(candidates)
    best = 0
    for order in itertools.permutations(choices):
        for v in itertools.product(*order):
            bits = sum([x+(True,True) for x in v],())[:-2]
            best = max(best,max(sum(bits[i:i+w-2]) for i in range(len(row)-w+1)))
    return best

def main():
    start = time.perf_counter()
    grams = training()
    for n,d in [(10,2),(12,3),(16,4)]:
        for i in range(4):
            row = [(j*19+13*i)%83 for j in range(n)]
            test = internals(row,d,'ATÖ',grams)
            for w in [4,n-1]:
                assert bound(test,w)==brute(row,d,'ATÖ',grams,w)
    for lang in ['EN','FI']:
        text = verse(lang)[:60]
        for d,k in [(20,B),(22,A)]:
            v = internals(scatter(text,d,k),d,k,grams)
            for w,scores in zip([24,40],counts(text,grams)):
                assert bound(v,w)>=max(scores)
    from replay import inputs
    rows,_ = inputs()
    data = {}
    for d,k in [(20,B),(22,A)]:
        cases = []
        for row in rows:
            v = internals(row,d,k,grams)
            cases.append([bound(v,w) for w in [24,40]])
        data[str(d)] = cases
        print(d,cases,flush=True)
    windows = json.loads((OUT/'windows.json').read_text())
    target = [min(a[1] for a in v) for v in zip(*windows['reference'].values())]
    for label,table in [('translated',windows['envelope']),('20',data['20']),('22',data['22'])]:
        edits = [[max(0,(floor-x+2)//3) for floor,x in zip(target,pair)] for pair in table]
        data[label+'_edits'] = edits
        if label=='translated':
            data['ranks'] = [[(e+1)//2 for e in pair] for pair in edits]
    data['seconds'] = time.perf_counter()-start
    print(data['seconds'])
    (OUT/'fragments.json').write_text(json.dumps(data,indent=1)+'\n')

if __name__=='__main__':
    main()

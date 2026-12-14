"""Which local failures need the fixed-cut hypothesis?"""
from collections import Counter
import json
import random
import time

import inputs as inp
from checks import indices


def loose(index, wire, d, b, names, safe):
    live = [0]*index.length
    def visit(t,node,p,pos):
        for a, child, count in index.children(node,t):
            r = names[a]
            if t == 0:
                if d[r] != wire[0]:
                    continue
                new = pos
            else:
                k = (b.IQ[pos[wire[t]]]-r) % b.m
                if k not in b.cuts or safe and k not in b.allowed[p]:
                    continue
                new = pos.translate(b.inv[k])
            live[t] += count
            if t+1 < index.length:
                visit(t+1,child,r,new)
    visit(0,index.root,None,inp.screen.inverse(d))
    return live


def free(index, wire, deck, b, names, safe):
    totals = [0]*index.length
    todo = [(0,index.root,None,deck)]
    while todo:
        t, starts, last, d = todo.pop()
        if t:
            choices = {}
            for j in b.direct[safe][last]:
                q = b.acts[j]
                r = q.index(d.index(wire[t]))
                if r in names:
                    assert r not in choices
                    choices[r] = q
        for c, sub, hits in index.children(starts,t):
            r = names[c]
            if not t:
                if d[r] != wire[0]:
                    continue
                after = d
            elif r in choices:
                after = bytes(d[s] for s in choices[r])
            else:
                continue
            totals[t] += hits
            if t+1 < index.length:
                todo.append((t+1,sub,r,after))
    return totals


def verified(pair, wire, b, names, safe):
    v = loose(pair[0],wire,inp.D,b,names,safe)
    assert v == free(pair[1],wire,inp.D,b,names,safe)
    return v


def main():
    start = time.perf_counter()
    tables,_ = inp.banks()
    books = {n: inp.source(n)[0] for n in inp.BOOKS}
    ix = {n: indices(text) for n,text in books.items()}
    tests = Counter()
    rng = random.Random(696)
    for b in tables.values():
        text = books[b.n]
        names = rng.choice(inp.namings(b.n,b.read))
        for safe in (0,1):
            dom = b.direct[safe]
            i = rng.randrange(len(text)-24)
            fixed = {r:rng.choice(dom[r]) for r in names}
            for mode in ('fixed','changing'):
                chooser = fixed.__getitem__ if mode=='fixed' else lambda r:rng.choice(dom[r])
                wire, actions = inp.lib.encrypt(inp.D,names,b.acts,text[i:i+24],chooser)
                assert verified(ix[b.n][0],wire,b,names,safe)[-1]
                tests[mode] += 1
                if len(set(zip(text[i:i+23],actions))) > len(set(text[i:i+23])):
                    tests['effective_changes'] += 1
    ct,_ = inp.panels()
    rows,_ = inp.selected(tables)
    original = json.loads((inp.OUT/'eye.json').read_text())
    old = {(idx,j):data[0] for idx,j,data in original['settings']}
    totals = {}
    records = []
    for row in rows:
        b = tables[row['tag']]
        for j,names in enumerate(inp.namings(b.n,b.read)):
            previous = []
            for side in old[row['idx'],j]:
                x = side['passed']
                seq = []
                for v in reversed(side['fail']):
                    seq.append(x)
                    x += v
                previous.append(seq[::-1])
            for mode,safe in [('row',row['safe']),('any',0)]:
                if mode == 'row' or row['safe']:
                    new = [verified(pair,wire,b,names,safe) for pair,wire in zip(ix[b.n],ct)]
                else:
                    new = previous
                assert all(x>=y for a,z in zip(new,previous) for x,y in zip(a,z))
                totals.setdefault(mode,dict(both=0,live=[[0]*24,[0]*20]))
                totals[mode]['both'] += all(a[-1] for a in new)
                for side,seq in enumerate(new):
                    for t,v in enumerate(seq):
                        totals[mode]['live'][side][t] += v
                records.append([row['idx'], j, mode, new])
                previous = new
    result = dict(controls=tests,stats=totals, runs=records, total_s=time.perf_counter()-start)
    inp.save('relax.json', result)
    print(tests,totals,result['total_s'])


if __name__ == '__main__':
    main()

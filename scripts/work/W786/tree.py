"""Generate and independently verify rank-only branch proofs, omitting all spare events."""
from collections import Counter
import json
from itertools import product
import time

import model as m
from complete import Pair, BIN
from free_controls import enumerate_free
from practice import plant, texts
from screen import packets


def qualify(checker):
    counts = Counter()
    for size in (1, 2):
        for i in range(120):
            g = m.rng('tree-tiny', size, i)
            pool = g.sample(list(range(size))*3, 3*size)
            j = g.randint(1,2)
            ys = [[g.randrange(3*size+1) for _ in range(7)] for p in range(4)]
            if i%2:
                xs = [[g.randrange(size) for _ in range(7)] for p in range(4)]
                ys, _, _ = plant(g, xs, j, [g.choice(m.w.PERMS) for _ in range(7)], pool, False)
            sat = any(enumerate_free(ys, j, pool, d) for d in range(3*size))
            result = checker.test(ys, j, 0, pool)[0]
            assert result != -1 and (not sat or result==1)
            counts['tiny_sat' if sat else 'tiny_proof' if result==0 else 'tiny_open'] += 1
    wires, decks = m.inputs()
    for lang, book in m.books().items():
        for i, (name, rule, j) in enumerate(product(decks, m.w.RULES, m.v.JS)):
            g = m.rng('tree-full',lang,i)
            st = m.w.start_of(rule)
            pool = m.layout(0 if name=='D9' else 1+i%2, (i//2)%2, (i//3)%2, 'W')[0]
            sig = [g.choice(m.w.PERMS) for _ in range(160)]
            xs = texts(g, book, wires, st)
            ys, tags, d = plant(g, xs, j, sig, pool, True)
            m.check(ys, j, sig, pool, 'group', tags, d)
            for late in [0,25-st]:
                row = checker.test(ys,j,late,pool)
                assert row[0]==1
                counts[lang+'/true'] += 1
    return counts


def main():
    before = time.process_time()
    checker = Pair(BIN.with_name('verify_tree'), 119)
    try:
        data = dict(controls=qualify(checker), packets={})
        print(data, checker.spent, flush=True)
        for arm in ('full','late'):
            batch = list(packets(*m.inputs()))
            if arm=='late':
                # Complete at least one matched pair of controls before the
                # target, then fill out the rest within the shared cap.
                batch = [batch[0], batch[8], batch[-1]] + batch[1:8] + batch[9:-1]
            for name, wires, decks in batch:
                counts = Counter()
                seen, cache = set(), {}
                for stop, rule, mix, stride, j, direction in m.menus():
                    bn = m.STOPS[stop][0]
                    if (bn,rule) not in cache:
                        cache[bn,rule] = m.read(decks[bn], wires, rule)
                    ys = cache[bn,rule]
                    pool = m.layout(stop, mix, stride, direction)[0]
                    ident = (bn,rule,pool,j)
                    if ident in seen:
                        continue
                    seen.add(ident)
                    if ys is None:
                        counts['barred'] += 1
                        continue
                    code, _, nodes, length = checker.test(ys,j,0 if arm=='full' else 25-m.w.start_of(rule),pool)
                    status = {0:'proof',1:'open',-1:'cap'}[code]
                    counts[status] += 1
                    if code==0:
                        counts['nodes'] += nodes
                        counts['tree_entries'] += length
                    if name=='eyes':
                        key = '/'.join(map(str, (arm,stop,rule[1],mix,stride,j)))
                        data.setdefault('eyes',{})[key]=[status,nodes,length]
                assert len(seen)==360
                data['packets'][arm+'/'+name]=counts
                data.update(driver_cpu=time.process_time()-before, solver_cpu=checker.spent)
                print(arm, name, counts, checker.spent, flush=True)
                (m.OUT/'tree.json').write_text(json.dumps(data, indent=1)+'\n')
    finally:
        checker.close()


if __name__ == '__main__':
    main()

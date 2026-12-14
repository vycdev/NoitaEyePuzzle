"""Generate decision-only column constraints. No letter or shift assignment."""
from core import GEN, OUT, COPY, traces, variants, construct, Clock
from screen import columns, decision
from random import Random
from itertools import zip_longest
import json


def write(fp, name, sets):
    text = [' '.join(map(str,sorted(S))) for S in sets]
    fp.write(f'{name} {len(text)}\n')
    fp.writelines(f'{len(s.split())} {s}\n' for s in text)


def copies():
    clock = Clock()
    banks,_ = construct()
    glyphs, streams = traces()
    total = 0
    stats = json.loads((OUT/'decision.json').read_text())['first_failure_c']
    with (GEN/'copy.txt').open('w') as fp:
        for (deck, start), paths in streams.items():
            runs = [set(c-start for c in COPY)]
            ys = columns(paths)
            for use_z in [False, True]:
                count = 0
                kind = 'z' if use_z else 'y'
                for idx,q,b in variants(banks):
                    first,_ = decision(b,ys,use_z,[],runs)
                    for initial,t in enumerate(first[0]):
                        if t!=len(ys):
                            continue
                        zs = []
                        for wire in paths:
                            events = []
                            row = initial
                            for y in wire:
                                events.append(q[row].index(y))
                                row = events[-1] if use_z else y
                            zs.append(events)
                        assert all(zs[0][c-start]==zs[1][c-start] for c in COPY)
                        sets = [set(col)-{None} for col in zip_longest(*zs)]
                        write(fp,str(total),sets)
                        count+=1
                        total+=1
                    clock.check()
                assert count==stats[f'{deck}/c{start}/{kind}']['both'].get('pass',0)
    print(total,'copy-only cases', clock.check())


def controls():
    r = Random(740)
    with (GEN/'covers.txt').open('w') as fp:
        for n in [27,30]:
            for i in range(16):
                bank = r.sample(range(82),n)
                sets = []
                for t in range(100):
                    k = r.randrange(82)
                    sets.append({(j+k)%82 for j in r.sample(bank,9)})
                # Force the legal solution shape to make the positive test
                # tractable, split it over the first several nine-sets.
                for j in range(0,n,8):
                    sets.insert(0,set(bank[j:j+8])|{bank[-1]})
                sets.insert(0,set(bank))
                write(fp,str(n),sets)


if __name__=='__main__':
    controls()
    copies()

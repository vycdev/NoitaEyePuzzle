"""Independent shared-grille feasibility by direct route and clock sets."""
import itertools
import json
import time
from grille import ALPHABET, OUT, packet
from replay_bounds import boards


def compile_rows(rows):
    chars = set(ALPHABET[:30]+"\"'(),-.:;!?0123456789abcdefghijklmno")
    tables = []
    for panel,r in enumerate(rows):
        for start in range(0,len(r),36):
            v = r[start:start+36]
            table = []
            for j in range(len(v)):
                valid = [0]*len(v)
                for q,(k,d,z) in enumerate(itertools.product(range(8),[1,-1],[False,True])):
                    ch = 'KALEVALA'[(k+d*(j if z else j+start))%8]
                    allowed = {(ALPHABET.index(a)+ord(ch)-65)%83 for a in chars}
                    for i,x in enumerate(v):
                        if x in allowed:
                            valid[i] |= 1<<q
                table.append(valid)
            tables.append((panel,start//36,bytes(range(len(v),36)),table))
    return tables


def run():
    t = time.perf_counter()
    tables = compile_rows(packet()[2])
    subsets = list(itertools.chain.from_iterable(itertools.combinations(range(9),n) for n in (2,3)))
    # For each group, collect the union of possible clocks over all routes
    # at each ordinal, and the same union subject to one unchanging route.
    any_block = [[0]*120 for _ in range(4)]
    fixed = [0]*120
    full = (1<<32)-1
    for route in boards():
        live = [[full]*9 for _ in range(4)]
        same = [full]*9
        for panel,b,drop,table in tables:
            order = route.translate(None,drop) if drop else route
            mask = full
            for j,x in enumerate(order):
                mask &= table[j][x]
                if not mask:
                    break
            live[b][panel] = mask
            same[panel] &= mask
        for group,target in zip(live+[same],any_block+[fixed]):
            for x in range(9):
                if not group[x]:
                    continue
                for idx,y,z in links[x]:
                    target[idx] |= group[x]&group[y]&group[z]
    possible = [a&b&c&d for a,b,c,d in zip(*any_block)]
    elapsed = time.perf_counter()-t
    print(elapsed)
    (OUT/'direct_shared.json').write_text(json.dumps(dict(any_block=any_block,possible=possible,
                                                        fixed=fixed,seconds=elapsed))+'\n')


if __name__=='__main__':
    links = [[] for _ in range(9)]
    for i,subset in enumerate(itertools.chain.from_iterable(itertools.combinations(range(9),n) for n in (2,3))):
        links[subset[0]].append((i,subset[1],subset[-1]))
    run()

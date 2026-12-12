"""No permutation is selected or returned. Explicit replay of placement bounds."""
import json
import time
from grille import ALPHABET, NAMES, OUT, packet
from replay_bounds import boards


def main():
    start = time.perf_counter()
    routes = list(boards())
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ " + "\"'(),-.:;!?" + "0123456789abcdefghijklmno")
    assert len(allowed)==66
    output = {}
    for name,row in zip(NAMES,packet()[2]):
        results = []
        for b in range(0,len(row),36):
            block = row[b:b+36]
            key = [ALPHABET.index('KALEVALA'[(b+i)%8]) for i in range(len(block))]
            pulled = [[ALPHABET[(c-shift)%83] for c in block] for shift in key]
            narrow = [[int(v not in ALPHABET[:30]) for v in x] for x in pulled]
            broad = [[int(v not in allowed) for v in x] for x in pulled]
            a = z = len(block)
            drop = bytes(range(len(block),36))
            for route in routes:
                order = route.translate(None,drop) if drop else route
                x = y = 0
                for j,i in enumerate(order):
                    x += narrow[j][i]
                    y += broad[j][i]
                a = min(x,a)
                z = min(y,z)
            results.append([a,z])
        output[name] = results
        print(name,results,flush=True)
    (OUT/'direct_cost.json').write_text(json.dumps(dict(blocks=output,seconds=time.perf_counter()-start))+'\n')


if __name__=='__main__':
    main()

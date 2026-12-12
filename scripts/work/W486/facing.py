"""Necessary conditions for independent feedback on each side of the midpoint."""
from itertools import accumulate,product
from time import monotonic
import json

import trial as t
import audit
from bounds import SUPPORT

PUNCT = {t.ABC.index(x) for x in ".,:;!?'\"-()"}


def prefixes(row, allowed):
    plain = list(accumulate([int(x not in allowed) for x in row],initial=0))
    feedback = list(accumulate([0]+[int((b-a)%83 not in allowed)
                                     for a,b in zip(row,row[1:])],initial=0))
    return list(map(min,plain,feedback))


def splits(row,allowed):
    return [l+r for l,r in zip(prefixes(row,allowed),prefixes(row[::-1],allowed)[::-1])]


def direct(row,valid):
    def misses(z):
        return all((z-k)%83 not in valid for k in audit.K)

    def cost(seq):
        return min(sum(map(misses,seq)),sum(misses(b-a) for a,b in zip(seq,seq[1:])))

    return [cost(row[:i])+cost(row[i:][::-1]) for i in range(len(row)+1)]


def shared(row,allowed):
    def forward(fb):
        current = {(0,len(row),0):0}
        for j in range(len(row)):
            new = {}
            for (l,r,v),m in current.items():
                for x,y,z in [(l+1,r,row[l]),(l,r-1,row[r-1])]:
                    extra = 0 if fb and j==0 else int((z-v)%83 not in allowed)
                    state = x,y,z if fb else 0
                    new[state] = min(new.get(state,999),m+extra)
            current = new
        return min(current.values())

    # Reverse by adding removed endpoints back to each remaining interval.
    # Tables store the two costs conditioned on where the last removal was.
    def backward(fb):
        n = len(row)
        table = [[0,0] for _ in range(n+1)]
        for size in range(1,n+1):
            after = []
            for l in range(n-size+1):
                r = l+size
                values = []
                for prev in [row[l-1],row[r%n]]:
                    def loss(x):
                        if fb and size==n:
                            return 0
                        return ((x-prev if fb else x)%83) not in allowed
                    values.append(min(table[l+1][0]+loss(row[l]),table[l][1]+loss(row[r-1])))
                after.append(values)
            table = after
        return table[0][0]

    values = [forward(fb) for fb in [False,True]]
    assert values == [backward(fb) for fb in [False,True]]
    return min(values)


def synth(plain,fb):
    out = []
    prev = 68
    for i,x in enumerate(plain):
        prev = (x+audit.K[(5-i)%8]+(prev if fb else 0))%83
        out.append(prev)
    return out


def main():
    before = monotonic()
    base,_ = audit.read()
    bounds = json.loads((t.OUT/'bounds.json').read_text())
    checks = 0
    results = {}
    for alphabet, punct in product(SUPPORT,[False,True]):
        valid = alphabet | PUNCT if punct else alphabet
        allowed = {(v+k)%83 for v in valid for k in t.KEY}
        assert allowed == {v for v in range(83) if any((v-k)%83 in valid for k in audit.K)}
        for plant,left,right in product(list(t.plants())[:2],[False,True],[False,True]):
            pos = 0
            for panel in base:
                for row in panel:
                    n = len(row)
                    seq = plant[pos:pos+n]
                    pos += n
                    for cut in {0,1,n//2,(n+1)//2,n-1,n}:
                        c = synth(seq[:cut],left)+synth(seq[cut:],right)[::-1]
                        assert splits(c,allowed)[cut]==0
                        checks += 1
        table = []
        for i,panel in enumerate(base):
            costs = []
            for j,row in enumerate(panel):
                choices = splits(row,allowed)
                assert choices == direct(row,valid)
                n = len(row)
                balanced = min(choices[n//2],choices[(n+1)//2])
                both = shared(row,allowed)
                assert both <= bounds[str(len(alphabet))]['rows'][i][j]
                costs.append([balanced,min(choices),both])
            table.append(costs)
        total = [sum(x) for x in zip(*sum(table,[]))]
        final = [sum(x) for x in zip(*(panel[-1] for panel in table))]
        results[len(valid)] = dict(union=len(allowed),table=table,total=total,final=final)
        print(len(valid),len(allowed),total,final)
    results.update(seconds=monotonic()-before,plant_checks=checks)
    print(checks,results['seconds'])
    (t.OUT/'facing.json').write_text(json.dumps(results,indent=1)+'\n')


if __name__ == '__main__':
    main()

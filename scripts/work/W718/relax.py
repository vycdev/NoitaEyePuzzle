"""Recompute the full W681 two-row relaxation without pruning prior endpoints."""
from base import A, P, S, PRIOR, Budget, check_deal, replay, save, digest, ranges
from geometry import leaves, sweep_local, point, values
import json


def permissive(seq,n):
    # Every feasible length under the union has at least 81 raw labels.
    # Return one legal (forced,held) choice at each such length.
    seen = {seq[0]}
    assert seq[0] == seq[-1] and seq[0] not in seq[1:-1]
    for i,j in enumerate(seq[1:-1],2):
        seen.add(j)
        rem = n-len(seen)
        if len(seen) >= 81:
            yield i,(int(rem!=0),None if rem<2 else min(set(range(n))-seen))


def run():
    check = check_deal()
    old = json.loads(PRIOR.read_text())
    assert old['status']=='complete'
    historical = {(r['end'],r['bins']):r for r in old['first']+old['second']}
    receipts = []
    b = Budget()
    previous = {0:[]}
    for depth in (1,2):
        out = {}
        for offset,prior in sorted(previous.items()):
            x = S*pow(A,-offset,P)%P
            for n in (82,83):
                paths = set()
                starts = {}
                for code,poly in leaves(x,n,b):
                    assert code not in paths
                    paths.add(code)
                    if code.bit_length() < 83:
                        continue
                    seq = values(x,n,code)
                    for d,(f,h) in permissive(seq,n):
                        if d not in starts:
                            rows = prior+[(d,n,point(poly),f,h)]
                            replay(S,rows)
                            starts[d] = rows
                            out.setdefault(offset+d,rows)
                other,cells,horizon = sweep_local(x,n,b)
                assert paths == other
                # Independently determine the length window by last occurrences.
                ds = set()
                peak = 0
                for code in other:
                    limit = code.bit_length()-2
                    if limit < 81 and limit <= peak:
                        continue
                    first = {}
                    for i in range(limit-1,-1,-1):
                        z = x*pow(A,-i,P)%P
                        first[(n-1)*z//P+((code>>i)&1)] = i
                    peak = max(peak,len(first))
                    if len(first)>=81:
                        ds.update(range(sorted(first.values())[80]+1,limit+1))
                assert ds == starts.keys()
                record = historical.pop((x,n),None)
                if record:
                    assert record['paths'] == len(paths) and record['distances'] == sorted(ds)
                else:
                    assert not ds
                receipts.append(dict(offset=offset,end=x,n=n,paths=len(paths),cells=cells,gap=horizon,
                                     max_repeat=max(t.bit_length()-2 for t in paths),
                                     peak=peak,lengths=ranges(ds),sha256=digest(paths)))
                print(depth,offset,n,len(paths),cells,horizon,peak,ranges(ds),flush=True)
        if depth == 1:
            assert set(out) == set(range(225,253))
        previous = out
    assert not historical
    assert len(receipts) == 58 and sum(bool(row['lengths']) for row in receipts[2:])==7
    assert len(out) == 196
    save('relax',dict(check=check,rows=receipts,totals=ranges(out),resources=b.report()))
    print('independent pairs',len(out),b.report())


if __name__ == '__main__':
    run()

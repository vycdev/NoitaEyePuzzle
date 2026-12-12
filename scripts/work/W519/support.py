"""Count-only relaxations for W519. No mask or relabeling is recovered."""
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
import json
from time import perf_counter
from trial import OUT, MENU, ABC, SIZES, read, book, encode, route
from replay import positions


def span(row,width=30,m=83):
    # Number fitting on a circular arc, without selecting any translation.
    y = sorted(row)
    x = y+[v+m for v in y]
    j = best = 0
    for i,v in enumerate(y):
        while j<len(x) and x[j]<v+width:
            j += 1
        best = max(best,j-i)
    return best


def brute(row,width=30,m=83):
    return max(sum((v-i)%m<width for v in row) for i in range(m))


def exceptions(row,width=30):
    counts = Counter(row)
    cost = sum(sorted(counts.values(),reverse=True)[width:])
    assert cost==sum(max(0,sum(x>=t for x in counts.values())-width) for t in range(1,max(counts.values())+1))
    return cost


def evaluate(packet,suffix,control=False):
    first = defaultdict(list)
    second = defaultdict(list)
    for row in packet:
        n = len(row)
        if suffix:
            forward = positions(n,suffix)
            inverse = route(n,suffix)
        else:
            forward = [(i,0) for i in range(n)]
            inverse = range(n)
        for i,(j,_) in enumerate(forward):
            first[i].append(row[j])
        for j,i in enumerate(inverse):
            second[i].append(row[j])
    assert first==second
    costs = []
    for period in (30, max(first)+1):
        groups = defaultdict(list)
        for k,r in first.items():
            groups[k%period].extend(r)
        cost = sum(len(r)-span(r) for r in groups.values())
        assert cost==sum(len(r)-brute(r) for r in groups.values())
        if control:
            assert cost==0
        costs.append(cost)
    return costs


def main():
    start = perf_counter()
    tiny = 0
    for r in combinations_with_replacement(range(7),6):
        for w in range(1,8):
            assert span(r,w,7)==brute(r,w,7)
            exceptions(r,w)
            tiny += 1
    for lang in ['EN','FI']:
        stream = book(lang)
        rows = []
        for n in SIZES:
            p,stream = stream[:n],stream[n:]
            rows.append(p)
        for a in MENU+['']:
            evaluate([encode(row,a) for row in rows],a,True)
            shifted = [[(row[i]+(i%30)**2+70)%83 for i in route(len(row),a)] for row in rows]
            evaluate(shifted,a,True)
            assert exceptions([(x*17+2)%83 for row in rows for x in row])==0
    data = read()[2]
    arms = {}
    actual = json.loads((OUT/'trial.json').read_text())['texts']
    for a in MENU+['']:
        bound = evaluate(data,a)
        arms[a or 'wire'] = dict(period30=bound[0],unrestricted=bound[1])
        if a:
            ranks = [ABC.index(c) for s in actual[a] for c in s]
            arms[a].update(distinct=len(set(ranks)),any30=exceptions(ranks),
                           ordinary_loss=sum(v>=30 for v in ranks))
    out = dict(tiny=tiny,arms=arms,seconds=perf_counter()-start)
    print(out)
    (OUT/'support.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()

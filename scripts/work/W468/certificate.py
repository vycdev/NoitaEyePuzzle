"""Small first-block witnesses, independent of shared column sort."""
from itertools import product, combinations
import json
from time import perf_counter
from trial import OUT, KEYS, panels, independent


def cover(ranks,limit):
    sets = [{p for p,row in enumerate(ranks) if row[i]>=limit} for i in range(len(ranks[0]))]
    if len(set().union(*sets))<9:
        return None
    for size in range(1,len(sets)+1):
        for chosen in combinations(range(len(sets)),size):
            if len(set().union(*(sets[i] for i in chosen)))==9:
                return chosen


def main():
    start = perf_counter()
    rows,sizes = panels()
    result = {}
    for k,o,t in product(KEYS,['012','210'],['T','-']):
        w = len(KEYS[k])
        ranks = []
        for row,spans in zip(rows,sizes):
            assert spans[0]>=w
            x = row[2:2+w]
            flat = []
            for ch,v in zip(KEYS[k],x):
                if t=='T':
                    v = (v-ord(ch)+65)%125
                flat.extend(divmod(v//5,5))
                flat.append(v%5)
            y = [sum(flat[int(d)*w+i]*5**(2-r) for r,d in enumerate(o)) for i in range(w)]
            assert independent(x,(k,'body',o,'-'+t),True)==y
            z = independent(x,(k,'pair',o,'S'+t),True)
            assert [z[i] for i in sorted(range(w),key=KEYS[k].__getitem__)]==y
            ranks.append(y)
        c = cover(ranks,83)
        h = cover(ranks,100)
        assert c
        record = dict(minimal=c,high_only=h,ranks=[[v[i] for v in ranks] for i in c])
        label = ' '.join((k,o,t))
        result[label] = record
        print(label,record)
    (OUT/'certificate.json').write_text(json.dumps(dict(seconds=perf_counter()-start,cases=result))+'\n')


if __name__=='__main__':
    main()

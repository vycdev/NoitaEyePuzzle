"""Supplied-token and supplied-pool diagnostics. No inference on the Eyes."""
from audit import ROOT, Counter, comb, json, layout, rebuild, perf_counter


def compare(rows, res, key, lang, free, triples, starts):
    parent = {x:c.lower() for c,seq in key.items() for x in seq}
    vowels = 'aeiou' + ('yäö' if lang=='FI' else '')
    def both(j,i):
        return all(parent[rows[j][i+d]] in vowels for d in (-1,1))
    c = Counter()
    c['all'] = sum(x in res for a in rows for x in a)
    c['both_all'] = sum(both(j,i) for j,a in enumerate(rows)
                        for i in range(1,len(a)-1) if a[i] in res)
    c['zero_prob'] = 1
    for j in range(6,9):
        n = len(free[j])
        r = sum(rows[j][i] in res for i in free[j])
        c['free'] += r
        c['starts'] += sum(rows[j][i] in res for i in starts[j])
        c['zero_prob'] *= comb(n-len(starts[j]),r)/comb(n,r)
    c['zero'] = int(not c['starts'])
    for x in res:
        train,held = [[(j,i) for j in subset for i in triples[j] if rows[j][i]==x]
                      for subset in (range(6),range(6,9))]
        c['intact'] += len(held)
        c['both'] += sum(both(*pair) for pair in held)
        if train:
            c['transfer'] += len(held)
            for name,mapping in [('raw',lambda v:v),('letter',parent.get)]:
                for d in [-1,1]:
                    hist = Counter(mapping(rows[j][i+d]) for j,i in train)
                    top = sorted(hist,key=lambda k:(-hist[k],k))[:2]
                    c[name] += sum(mapping(rows[j][i+d]) in top for j,i in held)
    return c


def tail(ds):
    distribution = Counter({0:1})
    for d in ds:
        update = Counter()
        for x,n in distribution.items():
            update[x+d] += n
            update[x-d] += n
        distribution = update
    assert sum(distribution.values())==2**len(ds)
    return sum(v for k,v in distribution.items() if k>=sum(ds))/2**len(ds)


if __name__ == '__main__':
    start = perf_counter()
    meta = json.loads((ROOT/'plants.json').read_text())
    sizes,keep,tr,starts = layout()
    full = ([range(n) for n in sizes],[range(1,n-1) for n in sizes],
            [range(25,n,26) for n in sizes])
    report = {}
    for mode,geo in [('masked',(keep,tr,starts)),('full',full)]:
        records = {}
        for name,arm,rows,res in rebuild(meta,sizes):
            lang = name[:2]
            key = meta[lang]['trials'][int(name[2:])]['keys']['DOA'.index(arm)]
            records.setdefault(lang+arm,[]).append(compare(rows,res,key,lang,*geo))
        report[mode] = {}
        for k,r in records.items():
            total = Counter()
            for item in r:
                total.update(item)
            if k[-1]!='D':
                delta = [a['both_all']-b['both_all'] for a,b in zip(records[k[:2]+'D'],r)]
                total['differences'] = delta
                total['p'] = tail(delta)
            print(mode,k,dict(total))
            report[mode][k] = total
    (ROOT/'source.json').write_text(json.dumps(report))
    print(perf_counter()-start)

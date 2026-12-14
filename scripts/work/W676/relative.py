"""All affine relative jump encodings. Unknown phase certificate counts."""
from time import perf_counter
import json
from phases import count_first,count_second,terminal_tables,replay_tables
from programs import draw_source,ROOT,OUT
from replay import csv_rows,slots


def main():
    start = perf_counter()
    first = json.loads((OUT/'phases.json').read_text())
    assert first['primary']['covered']==first['check']['covered']==83**8
    raw = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    names = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    rows = [raw[n]['values'] for n in names]
    ref = csv_rows()
    d = draw_source()[0]
    inv = slots()[0]
    variants = [('numeric',list(range(83)),list(range(83))),
                ('slot',[d.index(x) for x in range(83)],inv),
                ('card',d,[inv.index(x) for x in range(83)])]
    reports = {}
    for kind,f,g in variants:
        for a in range(1,83):
            if kind=='numeric' and a==1:
                continue
            if perf_counter()-start >= 900:
                break
            paths = [[(a*(f[v]-f[u]))%83 for u,v in zip(row[2:],row[3:])] for row in rows]
            assert min(map(min,paths))>0
            alt = [[(a*g[y])%83 for y in row[2:]] for row in ref]
            tables = terminal_tables(paths,83)
            audit = replay_tables([[(v-u+83)%83 for u,v in zip(row,row[1:])] for row in alt],83)
            assert tables==audit
            order = sorted(range(9),key=lambda j:(sum(bool(x) for x in tables[j]),
                           sum(bin(x).count('1') for x in tables[j]),j))
            p = count_first([tables[i] for i in order],83,8,min(30,900-(perf_counter()-start)))
            order[1],order[2] = order[2],order[1]
            if perf_counter()-start >= 900:
                break
            q = count_second([audit[i] for i in order],83,8,min(30,900-(perf_counter()-start)))
            reports[f'{kind}/{a}'] = [p,q]
            if len(reports)%40 == 0:
                print(len(reports),perf_counter()-start,flush=True)
    total = sum(p['covered']==q['covered']==83**8 for p,q in reports.values())
    worst = max(max(i for i,v in enumerate(p['visited']) if v) for p,q in reports.values())+1
    result = dict(extended=total, unknown=245-total, most_rows_visited=worst,
                  proofs=reports,seconds=perf_counter()-start)
    print(total,worst,result['seconds'])
    (OUT/'relative.json').write_text(json.dumps(result,separators=(',',':'))+'\n')


if __name__ == '__main__':
    main()

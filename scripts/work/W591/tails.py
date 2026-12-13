"""Check the unmixed singletons and print just the sealed selection for the note."""
import csv
from itertools import groupby
from once import check, sealed, OUT, TRIGRAMS, NAMES, pin


def main():
    gate,_,_,_ = check()
    out = sealed(gate)
    rows = {name:[] for name in NAMES}
    with TRIGRAMS.open(encoding='utf-8-sig',newline='') as stream:
        for record in csv.DictReader(stream):
            rows[record['message']].append(int(record['value']))
    letters = gate.running.ABC[:29]
    texts = []
    results = {}
    for name,body in zip(NAMES,out['offer']['text']):
        text = ''.join(gate.running.ABC[k] for k in body)
        texts.append(text)
        raw = rows[name]
        assert len(raw) == len(text)+1
        runs = [len(list(g)) for ok,g in groupby(text,lambda x:x in letters) if ok]
        info = dict(outside=len(text)-sum(runs),longest=max(runs))
        if len(text)%2==0:
            prev,last = raw[-2:]
            tick = len(text)-1
            r = sum(z!=prev for z in range(last))
            singleton = (r-17*tick)%82
            assert singleton == body[-1]
            info['tail'] = [tick,prev,last,r,singleton]
        results[name] = info
    assert sum('tail' in d for d in results.values())==4
    gate.write(OUT/'tails.json',dict(utc=gate.utc(),seal=pin(OUT/'seal.json'),rows=results))
    print(results, sum(d['outside'] for d in results.values()))
    with (OUT.parents[2]/'notes/work/WORK_W591.md').open('a',encoding='utf8') as f:
        f.write('\n## What was run\n\nRUN_DETAILS\n\n## Results\n\nRESULT_DETAILS\n\n')
        f.write('Complete sealed offer, one line per body in natural order, with no added separators within a body.\n\n```text\n')
        f.write('\n'.join(texts)+'\n```\n')


if __name__ == '__main__':
    main()

"""Independent scalar replay of phase screen via CSV-only data and integer ranks."""
from itertools import permutations, groupby
from pathlib import Path
import csv
import json
from time import perf_counter


def schedules(text):
    n = len(text)
    yield [0]*n
    for spelling in (text,''.join(sorted(text))):
        for direction in (spelling,spelling[::-1]):
            for i in range(n):
                y = [ord(c)-65 for c in direction[i:]+direction[:i]]
                yield y
                yield [-a for a in y]


def replay(payload,rows,key,pair):
    w = len(key)
    total,early,passed = 0,0,0
    clocks = list(schedules(key))
    powers = list(permutations((25,5,1)))
    # Tuples (h,m,l) are lane positions, not lane names.
    lanes = list(permutations(range(3)))
    for length in range(1,w+1):
        for reset in range(3):
            cuts = [0]
            phases = []
            for j in range(len(rows)):
                start = j==0 or (pair and rows[j]!=rows[j-1])
                if start:
                    last = j
                if j and (start or (j-last>=length and (j-last-length)%w==0)):
                    cuts.append(j)
                phases.append((j-[cuts[-1],last,0][reset])%w)
            cuts.append(len(rows))
            for shift in clocks:
                y = [(a-shift[b])%125 for a,b in zip(payload,phases)]
                for packed in powers:
                    pending = lanes
                    for a,b in zip(cuts,cuts[1:]):
                        n = b-a
                        stream = [v//p%5 for v in y[a:b] for p in packed]
                        keep = []
                        for h,m,l in pending:
                            for c in range(n):
                                if 25*stream[h*n+c]+5*stream[m*n+c]+stream[l*n+c]>82:
                                    break
                            else:
                                keep.append((h,m,l))
                        if a==0:
                            early += len(pending)-len(keep)
                        pending = keep
                        if not pending:
                            break
                    passed += len(pending)
                    total += len(lanes)
    return total,early,passed


def main():
    start = perf_counter()
    folder = Path('results/work/W468')
    baseline = json.loads((folder/'phases.json').read_text())['cases']
    with open('data/derived/trigrams.csv') as f:
        panels = {k:list(rows)[2:] for k,rows in groupby(csv.DictReader(f),lambda x:x['message'])}
    results = {}
    for key in ['KNOWLEDGETHROUGHPAIN','WISDOMTHROUGHSACRIFICE']:
        for scope in ['pair','body']:
            label = key[0]+' '+scope
            out = {}
            for name,rows in panels.items():
                values = [int(x['digits_base5'],5) for x in rows]
                pairs = [int(x['row_pair']) for x in rows]
                counts = replay(values,pairs,key,scope=='pair')
                assert counts[0]==baseline[label]['per_panel'] and counts[2]==0
                out[name] = counts
            results[label] = out
            print(label,sum(x[1] for x in out.values()),flush=True)
    seconds = perf_counter()-start
    print(seconds)
    (folder/'scalar.json').write_text(json.dumps(dict(seconds=seconds,cases=results))+'\n')


if __name__=='__main__':
    main()

"""Descriptive calibration for post hoc flexible placements, no selection credit."""
from collections import Counter
import csv
import json
from time import monotonic
from subprocess import run
from replay import controls, BIN
from screen import A, B, OUT, inputs, rng, shuffle

FAST = BIN.with_name('calibrate')
ARMS = ['N4','cue4']
MODES = ['free','continuous','restart']


def draw(arm,case,bodies):
    r = rng(arm,case)
    if arm == 'N4':
        return A+B,shuffle(bodies,r)[0]
    a = list(A)
    r.shuffle(a)
    return ''.join(a)+B,bodies


def line(n,t,v):
    return f"{n} {t} "+' '.join(map(str,v[1:]))+'\n'


def native(lines, slow=False, verbose=False):
    if slow:
        # Ownership-first enumerator keeps 66 outside its loop.
        lines = [' '.join(l.split(' ',2)[:2])+' 66 '+l.split(' ',2)[2] for l in lines]
    exe = [BIN,'custom'] if slow else [FAST]+(['detail'] if verbose else [])
    p = run(exe,input=''.join(lines),text=True,capture_output=True,check=True)
    records = []
    for l in p.stdout.splitlines():
        n,*values = l.split()
        if slow:
            values = values[:7]+values[8:10]
        records.append((n,*map(int,values)))
    return records


def verify(data):
    lines = [line(n,A+B,v) for n,v in data.items()]
    with open(OUT/'cycles.tsv') as f:
        rows = list(csv.reader(f,delimiter='\t'))[1:]
        actual = [(r[0],*map(int,r[1:8]+r[9:11])) for r in rows]
    assert sorted(native(lines,verbose=True))==sorted(actual)
    tests = [line(n,A+B,v) for n,v in controls().items()]
    for arm in ARMS:
        t,d = draw(arm,1,data)
        tests += [line(arm,t,d['east1'])]
    assert sorted(native(tests,slow=True)) == sorted(native(tests,verbose=True))
    for n,*stats in native(lines):
        for k in range(3):
            selected = [r for r in actual if n==r[0] and (k==0 or r[7+k])]
            assert stats[k]==len(selected)
            assert stats[k+3]==min([r[6]-r[1]-22 for r in selected]+[999])
    print('verified',flush=True)


def grades(rows):
    result = {}
    for k,m in enumerate(MODES):
        result[m+'_hits'] = sum(r[1+k] for r in rows)
        result[m+'_panels'] = sum(r[1+k]>0 for r in rows)
        result[m+'_gap'] = min(r[4+k] for r in rows)
    return result


def main():
    start = monotonic()
    data,_ = inputs()
    verify(data)
    target = grades(native([line(n,A+B,v) for n,v in data.items()]))
    print(target,flush=True)
    stats = {}
    raw = []
    for arm in ARMS:
        results = []
        for base in range(1,1000,27):
            lines = []
            for case in range(base,base+27):
                t,d = draw(arm,case,data)
                lines.extend(line(n,t,v) for n,v in d.items())
            counts = native(lines)
            assert len(counts)==243
            for i in range(27):
                packet = counts[9*i:9*i+9]
                assert [r[0] for r in packet]==list(data)
                scores = grades(packet)
                results.append(scores)
                raw.append([arm,base+i,*scores.values()])
            if base in (1,271,541,811):
                print(arm,base,monotonic()-start,flush=True)
        assert len(results)==999
        for key,value in target.items():
            vals = sorted(r[key] for r in results)
            high = sum(v>=value for v in vals)
            low = sum(v<=value for v in vals)
            tail = low if key.endswith('_gap') else high
            stats[arm+'_'+key] = dict(target=value,extreme=tail,p=(1+tail)/1000,
                                        q025_med_q975=[vals[i] for i in (24,499,974)])
    p = 0
    for i,rec in enumerate(sorted(stats.values(),key=lambda x:x['p'])):
        p = min(1,max(p,rec['p']*(len(stats)-i)))
        rec['holm'] = p
    with open(OUT/'calibration.tsv','w') as f:
        writer = csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow(['arm','case',*target])
        writer.writerows(raw)
    (OUT/'calibration.json').write_text(json.dumps(dict(seconds=monotonic()-start,stats=stats),indent=2)+'\n')
    print(monotonic()-start,flush=True)


if __name__ == '__main__':
    main()

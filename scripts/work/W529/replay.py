"""CSV-only inverse clocks and independent N generator."""
import csv
import hashlib
import json
import random
import time
from collections import Counter
from functools import cache
from math import gcd
from pathlib import Path
from test import ABC, OUT, MENU, NAMES, RUN, verse, scatter, decode, shuffled

def inputs():
    rows = {name:[] for name in NAMES}
    for r in csv.DictReader(Path('data/derived/trigrams.csv').open()):
        seq = rows[r['message'][0].upper()+r['message'][-1]]
        assert len(seq)==int(r['index'])
        seq.append(int(r['value']))
    chart = sorted({v for s in rows.values() for v in s[1:]})
    raw = [[chart.index(v) for v in s[2:]] for s in rows.values()]
    lines = Path('data/reference_texts/kalevala_finnish_pg7000.txt').read_text().splitlines()
    words = [''.join(lines[i].strip().rstrip(',').upper().split()) for i in [576,605]]
    settings = {}
    for a in MENU:
        w,k = words if a[0]=='A' else words[::-1]
        d = {'+':len(w),'-':-len(w),'1':1}[a[2]]
        settings[a] = (d,k[::-1] if a.endswith('R') else k)
    assert settings==MENU and len(chart)==83
    return raw,chart.index(66)

@cache
def inverse(n,d):
    g = gcd(n,d)
    period = n//g
    m = pow(d//g,-1,period)
    return [(j%g)*period+((j//g)*m)%period for j in range(n)]

def permute(rows,marker,arm,i,k):
    src = random.Random(int(hashlib.sha256(f'W529|{arm}|{i}'.encode()).hexdigest(),16))
    result = []
    for row in rows:
        while True:
            x = row.copy()
            for j in range(len(x)-1,k,-1):
                h = src.randrange(k,j+1)
                x[j],x[h] = x[h],x[j]
            if x[0]!=marker and not any(x[j-1]==x[j] for j in range(1,len(x))):
                result.append(x)
                break
    assert result==shuffled(rows,marker,i,k,arm)
    return result

def score(rows):
    table,outputs = {},{}
    for a,(d,key) in MENU.items():
        shifts = list(map(ABC.index,key))
        scores,lines = [],[]
        for row in rows:
            p = [None]*len(row)
            for x,t in zip(row,inverse(len(row),d)):
                p[t] = (x-shifts[t%len(key)])%83
            cur = high = 0
            for v in p:
                cur = cur+1 if v<30 or v>=68 else 0
                high = max(cur,high)
            s = decode(row,d,key)
            assert ''.join(map(ABC.__getitem__,p))==s
            assert high==max(map(len,RUN.findall(s)),default=0)
            scores.append(high)
            lines.append(s)
        table[a],outputs[a] = scores,lines
    return table,outputs

def winners(table):
    h = max(map(max,table.values()))
    return h,[a for a in table if max(table[a])==h]

def main():
    start = time.perf_counter()
    rows,marker = inputs()
    primary = json.loads((OUT/'test.json').read_text())
    tab,tx = score(rows)
    assert tab==primary['table'] and tx==primary['texts']
    h,arms = winners(tab)
    controls = {}
    for lang in ('EN','FI'):
        source = verse(lang)
        for arm,args in MENU.items():
            packet = []
            j = 0
            for row in rows:
                packet.append(scatter(source[j:j+len(row)],*args))
                j += len(row)
            table,lines = score(packet)
            assert ''.join(lines[arm])==source[:j]
            v,w = winners(table)
            assert arm in w and v==max(map(len,rows))
            controls[lang+arm] = w
    out = dict(controls=controls)
    for label,count,k in [('N',99,0),('N24',999,23)]:
        scores = []
        for i in range(count):
            table,lines = score(permute(rows,marker,label,i,k))
            v,w = winners(table)
            if v>max(scores,default=-1):
                best = dict(index=i,arms=w,lines=lines[w[0]])
            scores.append(v)
        if label=='N':
            assert scores==primary['null'] and best['lines']==primary['best']['lines']
        p = (1+sum(x>=h for x in scores))/(count+1)
        out[label] = dict(hist=dict(sorted(Counter(scores).items())),p=p,best=best)
        print(label,out[label]['hist'],p,best['index'],best['arms'])
    out['seconds'] = time.perf_counter()-start
    print(Counter(map(len,controls.values())),out['seconds'])
    (OUT/'replay.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')

if __name__=='__main__':
    main()

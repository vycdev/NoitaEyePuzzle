"""Independent CSV route to event words, all order counts and null histograms."""
import csv
from collections import Counter
import hashlib
import itertools
import json
import random
import time
from pathlib import Path

OUT = Path('results/work/W498')
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
starts = [67,70,68]


def decode(n):
    high,low = divmod(n,25)
    middle,end = divmod(low,5)
    if not (high or end) and middle:
        return ' URDL'[middle]


def getpacket():
    byname = {k:[] for k in NAMES}
    for t in csv.DictReader(open('data/derived/trigrams.csv')):
        if int(t['index']):
            byname[t['message'][0].upper()+t['message'][-1]].append(int(t['digits_base5'],5))
    return list(byname.values())


def rebuild(data,obs=None):
    records = {}
    for j,xs in enumerate(data):
        modes = ['literal','local']
        if j>=6:
            modes += ['project','late']
        for mode in modes:
            for a in ([starts[j-6]] if mode=='late' else [0,24]):
                label = mode if mode=='late' else mode+str(a)
                if mode=='literal':
                    table = range(83)
                else:
                    ref = xs[a if mode=='local' else starts[j-6]:]
                    table = sorted(set(ref),key=ref.index)
                selected = {decode(i):x for i,x in enumerate(table) if decode(i)}
                times = {d:[t for t in range(a,len(xs)) if xs[t]==selected.get(d)] for d in 'URDL'}
                ev = sorted((t,d) for d,ll in times.items() for t in ll)
                words = [''.join(d for t,d in sorted((ll[h],d) for d,ll in times.items() if len(ll)>h))
                         for h in range(2)] + [''.join(d for t,d in ev)]
                if obs:
                    actual = obs[label][NAMES[j]]
                    assert actual['clocks']==times and actual['seq']==words and actual['labels']==selected
                for m,w in zip(('intro','return','stream'),words):
                    records.setdefault(label+'/'+m,[]).append(w)
    ret = {}
    for key,words in records.items():
        matches = Counter()
        for w in words:
            if len(set(w))==4 and all(len(set(w[i::4]))==1 for i in range(4)):
                matches[w[:4]]+=1
        ret[key] = [matches['ULDR'],matches['URDL'],max(matches.values(),default=0)]
        if obs:
            for h,o in enumerate(obs['orders']):
                arcs = set(zip(o,o[1:]+o[:1]))
                count = sum(len(w)>=4 and w==(o*len(w))[:len(w)] for w in words)
                wrong = sum(pair not in arcs for w in words for pair in zip(w,w[1:]))
                partial = sum(w==o[:3] and 'R' not in w for w in words)
                assert [count,count+partial,wrong]==[obs[key][k][h] for k in ['counts','compatible','violations']]
    return ret


def main():
    start = time.monotonic()
    report = json.loads((OUT/'screen.json').read_text())
    data = getpacket()
    assert rebuild(data,report['details'])==report['obs']
    hist = {k:[Counter(),Counter(),Counter()] for k in report['obs']}
    for case in range(999):
        r = random.Random(int(hashlib.sha256(('W498|N|%d'%case).encode()).hexdigest(),16))
        draw = []
        for x in data:
            t = x[24:]
            while True:
                r.shuffle(t)
                z = x[:24]+t
                if not any(z[j]==z[j-1] for j in range(24,len(x))):
                    draw.append(z)
                    break
        for key,row in rebuild(draw).items():
            for n,c in zip(row,hist[key]):
                c[str(n)]+=1
    assert hist==report['hist']
    print('Independent replay passed',time.monotonic()-start)


if __name__=='__main__':
    main()

"""Circular replay with signed indexing."""
from trial import ABC, OUT, MENU, inputs, shuffle, time, json
from collections import Counter
from pathlib import Path

def circular(row,arm):
    word,b,m = arm
    ring = list(range(83))
    for ch in reversed('WIZARDPHYSC'):
        ring.remove(ABC.index(ch))
        ring.insert(0,ABC.index(ch))
    h,sign = 0,1
    run = maximum = 0
    letters = []
    for t,card in enumerate(row):
        for op in (word if b else word[t%4]):
            if op=='D':
                sign = -sign
                h = (h+sign)%83
            if op=='A':
                j = (h+sign)%83
                ring[h],ring[j] = ring[j],ring[h]
            if op=='W': h = (h+sign)%83
            if op=='S': h = (h-sign)%83
        rank = (ring.index(card)-h)*sign%83
        ch = ABC[rank]
        letters.append(ch)
        run = run+1 if ch.isalpha() or ch==' ' else 0
        maximum = max(maximum,run)
        if m:
            # Compact the suffix toward the removed card, then prepend.
            for j in range(rank,82):
                ring[(h+j*sign)%83] = ring[(h+(j+1)*sign)%83]
            h = (h-sign)%83
            ring[h] = card
    return ''.join(letters),maximum

def run():
    t0 = time.perf_counter()
    res = json.loads((OUT/'trial.json').read_text())
    lines = Path('generated/work_W523/read.txt').read_text().splitlines()
    _,chart,payload = inputs()
    marker = chart.index(66)
    for tag,n in [('N',0),('prefix24',23)]:
        scores = []
        best = -1
        for case in range(-1,99):
            packet = payload if case<0 else shuffle(payload,marker,case,n,tag)
            for x,y in zip(packet,payload):
                assert x[:n]==y[:n] and Counter(x)==Counter(y)
                assert all(i!=j for i,j in zip([marker]+x,x))
            row = []
            for i,a in enumerate(MENU):
                text,peaks = zip(*(circular(x,a) for x in packet))
                if case<0:
                    assert list(text)==lines[10*i+1:10*i+10] and list(peaks)==res['eye'][i]
                elif max(peaks)>best:
                    best = max(peaks)
                    pick = [case,i,peaks.index(best),best]
                    read = list(text)
                row.append(max(peaks))
            if case>=0: scores.append(row)
        if n==0:
            assert scores==res['nulls'] and pick==res['best'] and read==lines[-9:]
        else:
            report = dict(pick=pick,read=read,scores=scores,
                          ge=sum(max(x)>=res['peak'] for x in scores),seconds=time.perf_counter()-t0)
            (OUT/'review.json').write_text(json.dumps(report,ensure_ascii=False)+'\n')
            print(pick,report['ge'],report['seconds'],*read,sep='\n')

if __name__=='__main__': run()

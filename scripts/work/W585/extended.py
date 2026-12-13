"""Run-length robustness with three independent wire controls."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
from time import monotonic
from trial import ABC, OUT, NAMES, ORDERS, DIGITS, load, rng, inverse, text, audit_books

ARMS = ['extended','masked','chart']
COUNT = 9999
BULK = Path('generated/work_W585')
ATLAS = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
PAT = [re.compile('[A-ZÅÄÖa-z ]+'),re.compile('[A-ZÅÄÖ ]+')]


def masks(data):
    full = json.loads(ATLAS.read_text())
    marks = [set() for _ in NAMES]
    assert len(full['rows'])==18
    for row in full['rows']:
        for name,(a,b) in zip(row['bodies'],row['coordinates']):
            words = data[name][a:b]
            pattern = list(dict.fromkeys(words))
            assert [pattern.index(c) for c in words]==row['core_signature']
            marks[NAMES.index(name)].update(range(a,b))
    assert sum(map(len,marks))==363
    return [s|set(range(24)) for s in marks]


def generate(data,mask,tag,j):
    gen = rng(tag,j)
    if tag=='chart':
        chart = [x for x in range(83) if x!=66]
        gen.shuffle(chart)
        chart.insert(66,66)
        return [[chart[c] for c in r[1:]] for r in data.values()]
    out = []
    for k,row in enumerate(data.values()):
        free = [i for i in range(1,len(row)) if tag=='extended' or i not in mask[k]]
        x = row.copy()
        while True:
            ranks = [row[i] for i in free]
            gen.shuffle(ranks)
            for i,c in zip(free,ranks):
                x[i]=c
            if all(a!=b for a,b in zip(x,x[1:])):
                out.append(x[1:])
                break
    return out


def panels(rows):
    return [[max(map(len,p.findall(row)),default=0) for row in rows] for p in PAT]


def stats(packet,order):
    metrics = [panels(text(packet,order,b)['rows']) for b in (0,1)]
    return [max(sorted(m[u],reverse=True)[r] for m in metrics)
            for u in (0,1) for r in (0,2)]


def blocks(data,mask,tag):
    for start in range(0,COUNT,100):
        batch = bytearray()
        for i in range(start,min(COUNT,start+100)):
            for row in generate(data,mask,tag,i):
                batch.extend(row)
        yield batch


def run(cmd,batch):
    raw = subprocess.check_output(['generated/work_W585/'+cmd],input=batch)
    result = [list(map(int,s.split())) for s in raw.splitlines()]
    assert len(result)*1018==len(batch)
    return result


def holm(tails):
    ans = {}
    last = 0
    for j,k in enumerate(sorted(tails,key=tails.get)):
        last = min(1,max(last,(len(tails)-j)*tails[k]))
        ans[k] = last
    return ans


def main():
    start = monotonic()
    data = load()
    mask = masks(data)
    packet = [r[1:] for r in data.values()]
    scores = [stats(packet,o) for o in ORDERS]
    target = scores[0]
    tails = {f'order-{k}':sum(v[k]>=x for v in scores)/720 for k,x in enumerate(target)}
    obs = target+[sum(v[0]>=target[0] for v in scores),max(v[0] for v in scores)]
    assert run('extended',bytes(sum(packet,[])))==[obs]
    rec = dict(obs=obs,per_panel=[],orders=scores,windows=[],verse={})
    for lang,book in audit_books().items():
        rec['verse'][lang]=panels([''.join(ABC[x] for x in book[1][:len(r)]) for r in packet])
    for b in (0,1):
        strings = text(packet,DIGITS,b)['rows']
        rec['per_panel'].append(panels(strings))
        for j,s in enumerate(strings):
            for m in PAT[0].finditer(s):
                if len(m.group())==target[0]:
                    clocks = range(1+m.start(),1+m.end())
                    rec['windows'].append([b,NAMES[j],m.start(),m.end(),m.group(),
                                           [x for x in clocks if x in mask[j]]])
    print(obs,rec['windows'],flush=True)
    for tag in ARMS:
        then = monotonic()
        v = []
        sha = hashlib.sha256()
        for block in blocks(data,mask,tag):
            sha.update(block)
            v.extend(run('extended',block))
        assert len(v)==COUNT
        for k,x in enumerate(target):
            tails[f'{tag}-{k}']=(1+sum(y[k]>=x for y in v))/(1+COUNT)
        j = max(range(COUNT),key=lambda j:v[j][0])
        null = generate(data,mask,tag,j)
        texts = [text(null,DIGITS,b) for b in (0,1)]
        b = max(range(2),key=lambda b:max(panels(texts[b]['rows'])[0]))
        assert max(panels(texts[b]['rows'])[0])==v[j][0]
        rec[tag] = dict(seconds=monotonic()-then,packet_hash=sha.hexdigest(),
                        scores_hash=hashlib.sha256(json.dumps(v).encode()).hexdigest(),
                        distributions=[sorted(Counter(col).items()) for col in zip(*v)],
                        global_ge=sum(x[5]>=obs[5] for x in v),
                        joint=sum(x[0]>=obs[0] and x[4]<=obs[4] for x in v),
                        strongest=[j,v[j],texts[b]])
        print(tag,rec[tag]['seconds'],j,v[j],flush=True)
    rec.update(tails=tails,adjusted=holm(tails),seconds=monotonic()-start)
    (OUT/'extended.json').write_text(json.dumps(rec,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()

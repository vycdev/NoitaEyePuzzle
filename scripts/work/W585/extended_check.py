"""Reproduce the Monte Carlo summary via alternative generation, scoring and ranking."""
import hashlib
from itertools import chain
import json
from pathlib import Path
import subprocess
from time import monotonic
from replay import OUT, read, gen, recover, prepare, ORDERS, RUN
import re

NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
CAPS = re.compile('[A-ZÅÄÖ ]+')


def perm(v,g):
    v = v.copy()
    for i in reversed(range(1,len(v))):
        j = g.getrandbits((i+1).bit_length())
        while j>i:
            j = g.getrandbits((i+1).bit_length())
        v[i],v[j] = v[j],v[i]
    return v


def make(rows,free,tag,j):
    g = gen(tag,j)
    if tag=='chart':
        ranks = list(range(83))
        ranks.remove(66)
        chart = dict(zip(ranks,perm(ranks,g)))
        chart[66] = 66
        return [[chart[c] for c in r] for r in rows]
    packet = []
    for row,indices in zip(rows,free):
        orig = [row[i] for i in indices]
        while True:
            x = dict(zip(indices,perm(orig,g)))
            y = [x.get(i,c) for i,c in enumerate(row)]
            if y[0]!=66 and not any(y[i]==y[i-1] for i in range(1,len(y))):
                packet.append(y)
                break
    return packet


def measures(rows,k):
    result = []
    for b in (0,1):
        strings = recover(prepare(rows,b),k,b)
        v = []
        for pattern in (RUN,CAPS):
            scores = sorted(max(map(len,pattern.findall(s)),default=0) for s in strings)
            v += [scores[-1],scores[-3]]
        result.append(v)
    return list(map(max,zip(*result)))


def main():
    start = monotonic()
    _,_,rows = read()
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    restricted = [set(range(23,len(r))) for r in rows]
    for pair in atlas['rows']:
        for name,(u,v) in zip(pair['bodies'],pair['coordinates']):
            restricted[NAMES.index(name)].difference_update(range(u-1,v-1))
    records = {}
    eye = [measures(rows,k) for k in range(720)]
    records['orders_hash'] = hashlib.sha256(json.dumps(eye).encode()).hexdigest()
    for tag in ['extended','masked','chart']:
        then = monotonic()
        sha = hashlib.sha256()
        values = []
        free = list(map(sorted,restricted)) if tag=='masked' else [list(range(len(r))) for r in rows]
        for j in range(0,9999,512):
            data = [make(rows,free,tag,i) for i in range(j,min(j+512,9999))]
            wire = bytes(chain.from_iterable(chain.from_iterable(data)))
            sha.update(wire)
            audit = subprocess.check_output(['generated/work_W585/extended_check'],input=wire,text=False)
            lines = audit.splitlines()
            assert len(lines)==len(data)
            for x,line in zip(data,lines):
                obs,count,top = map(int,line.split())
                row = measures(x,0)
                assert obs==row[0]
                values.append(row+[count,top])
        records[tag] = dict(packet_hash=sha.hexdigest(),
                            scores_hash=hashlib.sha256(json.dumps(values).encode()).hexdigest(),
                            seconds=monotonic()-then)
        print(tag,records[tag],flush=True)
    records['seconds'] = monotonic()-start
    (OUT/'extended_check.json').write_text(json.dumps(records)+'\n')
    if (OUT/'extended.json').exists():
        verify()


def verify():
    e = json.loads((OUT/'extended.json').read_text())
    v = json.loads((OUT/'extended_check.json').read_text())
    assert v['orders_hash']==hashlib.sha256(json.dumps(e['orders']).encode()).hexdigest()
    for tag in ['extended','masked','chart']:
        for k in ['packet_hash','scores_hash']:
            assert e[tag][k]==v[tag][k]
    print('All extended packet and score hashes agree.')


if __name__=='__main__':
    main()

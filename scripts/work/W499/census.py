"""Build and independently check the exact W060 affine sensitivity census."""
import math
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from collections import Counter
import screen as sc

BULK = Path('generated/work_W499').resolve()


def audit(text, prefix, selected):
    checked = 0
    wheels = {w:sc.offsets(w) for w in (24,26)}
    with open(prefix+'.audit') as f:
        for line in f:
            w,i,a,k,h,r = map(int,line.split())
            selected.remove((w,i,a))
            x = [v*a%83 for v in text[i:i+w]]
            patterns = Counter(sc.encode(x,wheels[w]))
            assert 17-patterns.pop(None,0)==k
            assert sum(math.comb(v,2) for v in patterns.values())==h
            assert sum(math.comb(v,2) for t,v in patterns.items() if w-1-max(t)>=4)==r
            checked += 1
    assert not selected
    return checked


def census(bank):
    prefix = str(BULK/bank)
    text = bytes([sc.solver.ALPHABET.index(' ')]).join(sc.gate.halves(bank))
    Path(prefix+'.txt').write_text(' '.join(map(str,text)))
    selected = set()
    eligible = {}
    with open(prefix+'.pick','w') as f:
        for w in (24,26):
            data = json.loads((sc.OUT/f'{w}-{bank}.json').read_text())
            eligible[w] = data['meta']['eligible']
            for i in data['meta']['starts']:
                print(w,i,file=f)
                selected.update((w,i,a) for a in range(1,83))
    started = time.perf_counter()
    subprocess.run([str(BULK/'census'),prefix],check=True)
    elapsed = time.perf_counter()-started
    result = dict(census_seconds=elapsed,checked=audit(text,prefix,selected))
    hist = {}
    with open(prefix+'.hist') as f:
        for line in f:
            w,a,k,n,h,r = map(int,line.split())
            hist[w,a,k] = n,h,r
    with open(prefix+'.totals') as f:
        for line in f:
            w,n,empty,rate,rich = line.split()
            w,n,empty = map(int,(w,n,empty))
            assert n+empty==eligible[w]
            slopes = []
            total = Counter()
            for a in range(1,83):
                count = 0
                score = 0
                for k in range(18):
                    windows,hits,m = hist[w,a,k]
                    if k>=2:
                        score += hits/math.comb(k,2)
                        count += windows
                    total.update(dict(windows=windows, hits=hits, rich=m, pairs=windows*math.comb(k,2)))
                slopes.append(score/count)
                total['empty'] += eligible[w]-count
            assert total['windows']==eligible[w]*82
            result[w] = dict(windows=n,empty_windows=empty,mean=float(rate),rich_mean=float(rich),
                counts=total,slopes=slopes,above=sum(v>=.01 for v in slopes))
            print(bank,w,n,rate,rich,total,min(slopes),max(slopes),slopes[0],result[w]['above'],flush=True)
    result['seconds'] = time.perf_counter()-started
    return result


if __name__=='__main__':
    BULK.mkdir(exist_ok=True,parents=True)
    start = time.perf_counter()
    local = sc.Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
    subprocess.run([str(local) if local.exists() else 'clang++','-std=c++17','-O3','scripts/work/W499/census.cpp','-o',str(BULK/'census')],
                   env=dict(os.environ,TMPDIR=str(BULK),CLANG_MODULE_CACHE_PATH=str(BULK/'cache'),xcrun_nocache='1'),check=True)
    result = {bank:census(bank) for bank in ('EN','FI')}
    result['seconds'] = time.perf_counter()-start
    result['files'] = {p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                       for bank in ('EN','FI') for ext in ('txt','pick','audit','hist','totals')
                       for p in [BULK/f'{bank}.{ext}']}
    (sc.OUT/'census.json').write_text(json.dumps(result,indent=1)+'\n')

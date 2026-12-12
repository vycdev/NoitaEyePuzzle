"""Fresh calibration of all fixed phase pairs for width 24."""
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import time
import screen as sc

BULK = Path('generated/work_W499').resolve()


def run(bank):
    begin = time.perf_counter()
    case = '24-'+bank
    key = hashlib.sha256(f'W499|fixed|{case}'.encode()).digest()
    prefix = str(BULK/('fixed-'+bank))
    if bank=='A':
        text = b''.join(sc.sample(24,'A')[0])
    else:
        text = b'\x1d'.join(sc.gate.halves(bank))
    Path(prefix+'.txt').write_text(' '.join(map(str,text)))
    subprocess.run([str(BULK/'fixed'),prefix,str(int.from_bytes(key[:8],'big')),
                    '24' if bank=='A' else '1'],check=True)
    tested = 0
    with open(prefix+'.sample') as f:
        for line in f:
            a = list(map(int,line.split()))
            start = a[0]
            x = a[1:25]
            assert sc.shape(x)==sc.shape(text[start:start+24])
            ys = []
            for p in range(17):
                row = sc.gate.encrypt_ranks(x,(p,1,0))
                assert row==a[25+24*p:49+24*p]
                ys.append(sc.shape(row) if all(u!=v for u,v in zip(row,row[1:])) else None)
            assert [0 if not ys[p] or not ys[q] else 1+int(ys[p]==ys[q])
                    for p,q in sc.PAIRS]==a[433:]
            tested += 1
    assert tested==512
    stats = []
    with open(prefix+'.counts') as f:
        for line in f:
            p,q,miss,hit = map(int,line.split())
            den = miss+hit
            mu = hit/den
            L = math.log(2*2*408/.05)
            margin = math.sqrt(2*mu*(1-mu)*L/(den-1))+7*L/(3*(den-1))
            stats.append([p,q,den,hit,mu,max(0,mu-margin),min(1,mu+margin)])
    assert [(z[0],z[1]) for z in stats]==sc.PAIRS
    report = dict(pairs=stats,certified_above=sum(z[5]>.01 for z in stats),
                  certified_below=sum(z[6]<.01 for z in stats),seconds=time.perf_counter()-begin)
    print(case,report['seconds'],report['certified_above'],report['certified_below'],
          max(stats,key=lambda x:x[4]),flush=True)
    return report


if __name__=='__main__':
    BULK.mkdir(parents=True,exist_ok=True)
    start = time.perf_counter()
    local = sc.Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
    subprocess.run([str(local) if local.exists() else 'clang++','-std=c++17','-O3','scripts/work/W499/fixed.cpp','-o',str(BULK/'fixed')],
                   env=dict(os.environ,TMPDIR=str(BULK),CLANG_MODULE_CACHE_PATH=str(BULK/'cache'),
                            xcrun_nocache='1'),check=True)
    result = {bank:run(bank) for bank in ('A','EN','FI')}
    result['seconds'] = time.perf_counter()-start
    result['files'] = {p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                       for bank in ('A','EN','FI') for ext in ('txt','sample','counts')
                       for p in [BULK/f'fixed-{bank}.{ext}']}
    (sc.OUT/'fixed.json').write_text(json.dumps(result,indent=1)+'\n')

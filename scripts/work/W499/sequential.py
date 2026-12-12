"""Fresh importance sampling for the eight borderline fixed pairs."""
import hashlib
import json
import math
import os
import subprocess
import time
import screen as sc
from census import BULK

if __name__=='__main__':
    start = time.perf_counter()
    local = sc.Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
    subprocess.run([str(local) if local.exists() else 'clang++','-std=c++17','-O3',
                    'scripts/work/W499/sequential.cpp','-o',str(BULK/'sequential')],
                   env=dict(os.environ,TMPDIR=str(BULK),CLANG_MODULE_CACHE_PATH=str(BULK/'cache')),check=True)
    fixed = json.loads((sc.OUT/'fixed.json').read_text())
    menu = [(bank,p,q) for bank in ('A','EN','FI') for p,q,_,_,_,lo,hi in fixed[bank]['pairs']
            if lo<=.01<=hi]
    assert len(menu)==8
    results = {}
    for bank,p,q in menu:
        case = f'{bank}-{p}-{q}'
        seed = int.from_bytes(hashlib.sha256(f'W499|sequential|{case}'.encode()).digest()[:8],'big')
        out = subprocess.check_output([str(BULK/'sequential'),str(BULK/(bank+'.txt')),
                                       str(p),str(q),str(seed)],text=True)
        a,b,c,n,s,sq,d = out.split()
        n,d = int(n),int(d)
        mu = (float(s)-.01*d)/n
        var = (float(sq)-n*mu**2)/(n-1)
        L = math.log(2*16/.05)
        margin = math.sqrt(2*var*L/n)+1.01*7*L/(3*(n-1))
        results[case] = dict(n=n,eligible=d,sum_weight=float(s),sum_square=float(sq),
                             ratio=float(s)/d,contrast=mu,variance=var,lower=mu-margin,upper=mu+margin)
        print(case,results[case],flush=True)
    results['toy'] = list(map(int,(a,b,c)))
    results['seconds'] = time.perf_counter()-start
    (sc.OUT/'sequential.json').write_text(json.dumps(results,indent=1)+'\n')

"""Cross-check slope one against whole-edition and original sampled windows."""
import json
import math
import os
import subprocess
import time
import screen as sc
from census import BULK


def run(bank):
    prefix = str(BULK/bank)
    out = subprocess.check_output([str(BULK/'direct'),prefix],text=True)
    parsed = [list(map(int,line.split())) for line in out.splitlines()]
    with open(prefix+'.hist') as f:
        rows = [list(map(int,line.split())) for line in f]
    assert parsed==[[w,k,n,h,r] for w,a,k,n,h,r in rows if a==1]
    result = {}
    with open(prefix+'.audit') as f:
        subset = {(w,i):(k,h) for w,i,a,k,h,r in (map(int,line.split()) for line in f) if a==1}
    for width in (24,26):
        starts = json_load(f'{width}-{bank}')['meta']['starts']
        assert json_load(f'{width}-{bank}')['meta']['total']==json_load(f'{width}-{bank}')['meta']['eligible']
        valid = [(k,h) for k,h in (subset[width,i] for i in starts) if k>=2]
        n = sum(n for w,k,n,h,r in parsed if w==width and k>=2)
        mean = sum(h/math.comb(k,2) for w,k,z,h,r in parsed if w==width and k>=2)/n
        rate = sum(h/math.comb(k,2) for k,h in valid)/len(valid)
        result[width] = dict(n=n,mean=mean,sample_n=len(valid),sample=rate)
    return result


def json_load(name):
    return json.loads((sc.OUT/(name+'.json')).read_text())


if __name__=='__main__':
    start = time.perf_counter()
    local = sc.Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
    subprocess.run([str(local) if local.exists() else 'clang++','-std=c++17','-O3','scripts/work/W499/direct.cpp','-o',str(BULK/'direct')],
                   env=dict(os.environ,TMPDIR=str(BULK),CLANG_MODULE_CACHE_PATH=str(BULK/'cache'),
                            xcrun_nocache='1'),check=True)
    result = {bank:run(bank) for bank in ('EN','FI')}
    result['seconds'] = time.perf_counter()-start
    print(result)
    (sc.OUT/'direct.json').write_text(json.dumps(result,indent=1)+'\n')

from time import perf_counter
from pathlib import Path
from collections import Counter
import json
from hashlib import sha256
from itertools import product
import subprocess
import struct
from packet import load,menu,rng
from run import OUT,plant,flip,verify
from binary import deg,scan,clock
from replay import reduce_column

EXE = Path('generated/work_W661/trims')


def calc(bits,w,k):
    arg = (' '.join([str(w),str(k)]+bits)+'\n').encode()
    return subprocess.check_output([str(EXE)],input=arg)


def screen(bits,w,R):
    m = min(map(len,bits))
    raw = calc(bits,w,0)
    assert raw==calc(bits,w,1) and len(raw)==m*(m+1)
    cells = {(0,0),(0,m-1),(m-1,0)}
    while len(cells)<min(m*(m+1)//2,67):
        l,r = R.randrange(m),R.randrange(m)
        if l+r<m:
            cells.add((l,r))
    hist = Counter()
    hits = []
    it = struct.iter_unpack('<H',raw)
    for l in range(m):
        for r in range(m-l):
            q = next(it)[0]-1
            hist[q]+=1
            if (l,r) in cells or q<0 or q>=8:
                sub = [b[l:len(b)-r] for b in bits]
                assert deg(reduce_column(sub)[2])==q
                if q<0 or q>=8:
                    a = verify(sub,scan(sub,8,max(32,q)),8,max(32,q))
                    hits.append([l,r,a])
    return dict(hist=hist,checks=len(cells),large=hits,sha256=sha256(raw).hexdigest())


def controls():
    counts = Counter()
    for i,w in enumerate([7,9]*4):
        R = rng('cuts',i)
        n = [3,5,7,4,11,8,9,10,6]
        g = [0x105,0x1b1,0x231,0x405][i//2]
        l,r = R.randrange(1,8),R.randrange(1,8)
        s,t,bits = plant(R,g,[v*w-l-r for v in n])
        for z in [bits,flip(bits,1,1)]:
            full = [format(R.getrandbits(l),f'0{l}b')+x+format(R.getrandbits(r),f'0{r}b') for x in z]
            a = screen(full,w,R)
            hit = any(u==l and v==r and g in d['hits'] for u,v,d in a['large'])
            if z==bits:
                assert hit
                counts['intact']+=1
            else:
                assert clock(z[1],g,s)!=t
                counts['changed']+=1
                counts['refit']+=hit
            counts['trim_cells']+=sum(a['hist'].values())
    return counts


if __name__=='__main__':
    start = perf_counter()
    out = {'controls':controls()}
    print(out,flush=True)
    c,rows = load()
    for i,(name,bits) in enumerate(menu([[x]+t for x,t in zip(c,rows)])):
        if name[0]!='B' or 'rank' in name:
            continue
        w = 9 if 'digits' in name else 7
        a = screen(bits,w,rng('spot',i))
        out[name] = a
        print(name,a['hist'],len(a['large']),perf_counter()-start,flush=True)
    out['seconds'] = perf_counter()-start
    (OUT/'trims.json').write_text(json.dumps(out,indent=2)+'\n')

"""Interior systematic checks, including reflection and byte order alternatives."""
from time import perf_counter
from pathlib import Path
from collections import Counter
import json
from hashlib import sha256
import struct
import subprocess
from packet import load,menu,rng
from run import OUT,plant,flip,verify
from binary import deg,clock,scan
from replay import reduce_column

EXE = Path('generated/work_W661/field')


def transform(field,ori):
    if ori==0:
        return field
    if ori==1:
        return field[::-1]
    chunks = [field[i:i+8] for i in range(0,len(field),8)]
    if ori==2:
        return ''.join(reversed(chunks))
    return ''.join(x[::-1] for x in chunks)


def rearrange(b,d,ori,side,t):
    j = len(b)-t-d if side else t
    return b[:j]+b[j+d:]+transform(b[j:j+d],ori)


def read(bits,w,route,lo,hi):
    arg = ' '.join(map(str,[w,route,lo,hi]+bits))+'\n'
    return subprocess.check_output([str(EXE)],input=arg.encode())


def screen(bits,w,R,lo=8,hi=32):
    m = min(map(len,bits))
    raw = read(bits,w,0,lo,hi)
    assert raw==read(bits,w,1,lo,hi)
    hist = Counter()
    seen = 0
    large = []
    it = struct.iter_unpack('<H',raw)
    for d in range(lo,hi+1):
        for ori in range(4 if d in (16,24,32) else 2):
            for side in range(2):
                spot = R.randrange(m-d+1)
                for t in range(m-d+1):
                    q = next(it)[0]-1
                    hist[q]+=1
                    if t==spot or q<0 or q>=d:
                        seen += 1
                        z = [rearrange(b,d,ori,side,t) for b in bits]
                        assert deg(reduce_column(z)[2])==q
                        if q<0 or q>=d:
                            a = verify(z,scan(z,d,d),d,d)
                            large.append([d,ori,side,t,a])
    assert not list(it)
    return dict(hist=hist,spots=seen,large=large,sha256=sha256(raw).hexdigest())


def controls():
    out = Counter()
    for i in range(8):
        R = rng('fieldplant',i)
        w = [7,9][i%2]
        d = [8,11,16,24,17,32,24,16][i]
        ori,side = i%4,i//4
        g = (1<<d)|R.getrandbits(d)|1
        s,t,bits = plant(R,g,[v*w for v in [7,9,11,8,15,12,13,14,10]])
        pos = R.randrange(1,min(map(len,bits))-d)
        raw = []
        for b in bits:
            j = len(b)-pos-d if side else pos
            raw.append(b[:j]+transform(b[-d:],ori)+b[j:-d])
        assert [rearrange(b,d,ori,side,pos) for b in raw]==bits
        a = screen(raw,w,R,d,d)
        assert any(z[:4]==[d,ori,side,pos] and g in z[-1]['hits'] for z in a['large'])
        out['found']+=1
        bad = flip(raw,0,len(raw[0])-pos-d if side else pos)
        assert clock(rearrange(bad[0],d,ori,side,pos),g,s)!=t
        out['changed']+=1
        out['trials']+=sum(a['hist'].values())
    return out


if __name__=='__main__':
    start = perf_counter()
    out = {'controls':controls()}
    print(out,flush=True)
    c,rows = load()
    for f,ts in [('raw',[[x]+t for x,t in zip(c,rows)]),('body',rows)]:
        for i,(name,bits) in enumerate(menu(ts)):
            if 'rank' in name or (f=='raw' and name[0]=='P'):
                continue
            key = 'C'+name[1:] if f=='raw' else name
            w = 9 if 'digits' in key else 7
            a = screen(bits,w,rng('field'+f,i))
            out[key] = a
            print(key,a['hist'],len(a['large']),perf_counter()-start,flush=True)
    out['seconds'] = perf_counter()-start
    (OUT/'field.json').write_text(json.dumps(out,indent=2)+'\n')

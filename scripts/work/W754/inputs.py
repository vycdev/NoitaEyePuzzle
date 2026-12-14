"""Shared public inputs, controls and serialization. Run from repository root with -B."""
from pathlib import Path
import hashlib
import json
import random
import re
import sys
import time
import unicodedata
import subprocess
import itertools
import math
import numpy as np

HERE = Path(__file__).resolve().parent
assert Path.cwd() == HERE.parents[2] and __debug__
sys.path[:0] = [str(HERE.parent/d) for d in ('W733','W735')]
import shared as prior
import w735lib as masks

G = Path('generated/work_W754')
OUT = Path('results/work/W754')
STOPS = [('D9',1465118639),('D',278659395),('D1',1914101305)]
P = 2147483647
L = 80

def sha(buf):
    return hashlib.sha256(buf).hexdigest()

def save(name,d):
    buf = (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
    assert len(buf)<1<<20
    (OUT/(name+'.json')).write_bytes(buf)
    print(name,len(buf),flush=True)

def line(values):
    return ' '.join(map(str,values))+'\n'

def books():
    out = {}
    for tag,(text,alpha,idx) in prior.sources().items():
        path = [prior.w21.KAL_EN,prior.w21.KAL_FI][tag=='FI']
        raw = Path(path).read_text('utf8')
        norm = unicodedata.normalize("NFC",raw).upper()
        check = ' '.join(''.join(c if c in alpha else ' ' for c in norm).split())
        offsets = [m.start() for m in re.finditer(r'\S+',check) if m.start()+L<=len(check)]
        assert text==check and offsets==[i for i in idx.tolist() if i+L<=len(text)]
        b = bytes(map(alpha.index,text))
        out[tag] = (len(alpha),b,offsets)
    return out

def bookbuf(book):
    a,b,off=book
    return line([a,len(b),len(off)])+line(b)+line(off)

def mapset(stop,n=L):
    q = masks.maps(stop,n)
    alt = masks.shuffles_independent(stop,n)
    assert np.array_equal(q['W'][0],alt)
    assert np.array_equal(q['I'][0],np.argsort(alt,axis=1))
    digits=[]
    s=stop
    for i in range(n):
        s,r=prior.w9.draw_round(s,82)
        assert s==stop*pow(16807,i+1,P)%P and r==(162*s+P)//(2*P)
        digits.append(r)
    m=np.asarray(digits)[:,None]
    return {**q,'R':((np.arange(82)+m)%82,(np.arange(82)-m)%82)}

def configs(n=L,kind=('W','I','R')):
    decks=prior.deals()
    for name,stop in STOPS:
        B=decks['D9' if name=='D9' else 'D']
        maps=mapset(stop,n)
        for start,k in itertools.product((1,3),kind):
            f,b=maps[k]
            assert np.array_equal(f[np.arange(n)[:,None],b],np.tile(np.arange(82),(n,1)))
            yield f'{name}_c{start}_{k}',B,start,f,b

def targets():
    wire=prior.w9.load_wires()
    raw=prior.eyes()
    out={}
    for tag,B,start,f,b in configs():
        deck=tag.split('_')[0]
        q=raw[f'{"D" if deck=="D1" else deck}-SD-c{start}']
        z=[]
        for i in (0,6):
            y=q[i][:L]
            fp=B[0] if start==1 else 5
            assert len(y)==L and masks.sd_trace(B,wire[i][start:start+L],fp)==y
            zi=masks.unmask(y,b).tolist()
            assert [list(row).index(v) for row,v in zip(f,y,strict=True)]==zi
            forward=[int(row[x]) for row,x in zip(f,zi,strict=True)]
            assert wire[i][:start]+masks.sd_encode(B,forward,fp)==wire[i][:start+L]
            z.append(bytes(zi))
        out[tag]=z
    return out

def aliases(traces):
    # Plus one global offset and multiplication by any unit preserve the decision.
    report={}
    for n in (40,64,80):
        for side in ('E1','E4','joint'):
            classes={}
            for tag,(u,v) in traces.items():
                z={'E1':u[:n],'E4':v[:n],'joint':u[:n]+v[:n]}[side]
                key=min(bytes((r*(a-z[0]))%82 for a in z) for r in range(1,82,2) if r!=41)
                classes.setdefault(key,[]).append(tag)
            report[side+str(n)]=[tags for tags in classes.values() if len(tags)>1]
    return report

def model(w,x,h,d):
    return bytes((x[c]+h[w[i-d] if i>=d else -1])%82 for i,c in enumerate(w))

def run_native(cmd,data):
    r=subprocess.run(cmd,input=data.encode(),capture_output=True,check=False)
    if r.returncode not in (0,2):
        print(r.stdout[-500:],r.stderr[-1000:])
        r.check_returncode()
    return r.stdout.decode(),r.returncode

"""Public inputs and compact receipts for W733. Run at repository root."""
import hashlib
import json
import random
import resource
import re
import sys
import time
import unicodedata
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
assert HERE.parents[2] == Path.cwd() and __debug__
sys.path.extend(str(HERE.parent/x) for x in ('W709','W721'))
import w709lib as w9
import w721lib as w21

OUT = Path('results/work/W733')
TMP = Path('generated/work_W733')
COEF = [divmod(i,82) for i in range(1,82**2)]
TIERS = (20,40,64)
KEYS = w9.KEYWORDS
assert len(KEYS) == len(set(KEYS)) == 8
LAWS = {lang+kind:tuple((82*j//n if kind=='S' else j) for j in range(n))
        for lang,n in [('EN',27),('FI',30)] for kind in ('J','S')}

def limit():
    resource.setrlimit(resource.RLIMIT_CPU, (1500,1500))
    return time.perf_counter()

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def save(name,data,started):
    raw = json.dumps(dict(data,wall_s=round(time.perf_counter()-started,5),
                          cpu_s=round(time.process_time(),5)),ensure_ascii=False,
                     indent=1).encode()+b'\n'
    assert len(raw) < 1<<20
    (OUT/(name+'.json')).write_bytes(raw)
    print(name,len(raw),round(time.process_time(),4),flush=True)

def files():
    return {f:sha(Path(f).read_bytes()) for f in [
        'data/derived/messages.json','data/derived/trigrams.csv','results/work/W671/deck.json',
        w21.KAL_EN,w21.KAL_FI,'scripts/work/W721/w721lib.py','scripts/work/W709/w709lib.py']}

def deals():
    receipt = json.loads(Path('results/work/W671/deck.json').read_bytes())
    d = list(range(83))
    p = 2147483647
    both = w21.decks()
    assert (receipt['initial_state'], receipt['p'],receipt['multiplier']) == (234899046,p,16807)
    for i in range(82,-1,-1):
        s = 234899046 * pow(16807,83-i,p) % p
        j = (2*s*i+p)//(2*p)
        d[i],d[j] = d[j],d[i]
        if i:
            assert receipt['j'][82-i] == j and receipt['raw_draws'][82-i] == s
        if i in (74,1,0):
            assert s == {74:1465118639,1:278659395,0:1914101305}[i]
            assert d == both['D9' if i==74 else 'D']
            assert d[74:] == receipt['c0_by_id']
    assert d == receipt['deck'] and receipt['state_after_shuffle'] == 278659395
    return both

def inverse(B,rule,msg):
    machine,frame = rule
    start = w21.start_of(*rule)
    top = B[0] if start==1 else 5
    pos = [B.index(c) for c in range(83)]
    if machine=='M':
        pos[B[0]],pos[top] = pos[top],pos[B[0]]
    out = []
    for c in msg[start:]:
        assert c!=top
        r = pos[c]
        if machine=='M':
            assert r>0 and pos[top]==0
            out.append(r-1)
            pos[top],pos[c] = r,0
            if frame.endswith('U1'):
                pos = [1+(i-1-r)%82 if i else 0 for i in pos]
        else:
            out.append(r-int(pos[top]<r))
        top = c
    return out

def wire(B,rule,ys,head):
    if rule[0]=='SD':
        return w21.enc_sd(B,ys,w21.start_of(*rule),head)
    return w21.enc_machine(B,ys,rule[1],head)

def traced(B,rule,msgs):
    Y,errors = w21.y_streams(B,msgs,rule)
    assert all(e is None for e in errors),errors
    start = w21.start_of(*rule)
    for msg,y in zip(msgs,Y,strict=True):
        assert inverse(B,rule,msg)==y and wire(B,rule,y,msg[:start])==msg
    return Y

def eyes():
    msgs = w9.load_wires()
    assert msgs == w21.load_messages() == w21.load_trigrams()
    assert all(r[1:3]==[66,5] for r in msgs)
    for group,n in [(msgs[:3],24),(msgs[-3:],20)]:
        assert len({tuple(m[1:1+n]) for m in group})==1
        assert len({m[n+1] for m in group})==3
    assert len(msgs[4]) > max(len(m) for i,m in enumerate(msgs) if i!=4)
    output = {}
    for deck,B in deals().items():
        assert B[74:]==[msg[0] for msg in msgs]
        for rule in w21.YRULES:
            tag = '-'.join((deck,)+rule)
            output[tag] = traced(B,rule,msgs)
    assert len(output)==12
    return output

def keyed(alpha,word):
    chars = ''.join(dict.fromkeys(c for c in word+alpha if c in alpha))
    assert sorted(chars)==sorted(alpha)
    return chars

def sources():
    out = {}
    for i,(tag,path) in enumerate([('EN',w21.KAL_EN),('FI',w21.KAL_FI)]):
        alpha = w9.ALPHA[i]
        raw = Path(path).read_text(encoding='utf8')
        norm = unicodedata.normalize('NFC',raw).upper()
        text = re.sub('[^'+alpha[:-1]+']+',' ',norm).strip()
        assert text==w9.normalize_text(raw,alpha)
        starts = [i for i in range(len(text)-63) if i==0 or text[i-1]==' ']
        assert starts==[m.start() for m in re.finditer(r'\S+',text) if m.start()+64<=len(text)]
        assert len(set(keyed(alpha,k) for k in KEYS)) == 8
        out[tag] = (text,alpha,np.array(starts,dtype=np.int32))
    return out

def encode(src,law,key,starts=None,length=64):
    text,alpha,idx = src
    if starts is None:
        starts = idx
    ranks = keyed(alpha,key)
    table = str.maketrans(dict(zip(ranks,LAWS[law])))
    vals = np.frombuffer(text.translate(table).encode('ascii'),dtype='u1')
    return np.lib.stride_tricks.sliding_window_view(vals,length)[starts]

def feed(x,a,b,m=82):
    return [(v+(a*x[i-1] if i else 0)+(b*x[i-2] if i>=2 else 0))%m for i,v in enumerate(x)]

def plant(rows,a,b,k,m=82):
    return [[(y+digit)%m for y,digit in zip(feed(row,a,b,m),k)] for row in rows]

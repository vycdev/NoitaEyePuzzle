"""Run python3 -B scripts/work/W627/trial.py from root."""
import hashlib, itertools, json, random, re, sys, time, unicodedata
from collections import deque, Counter
from pathlib import Path
sys.path.extend(['scripts/work/W556','scripts/work/W060'])
from guide import load, NAMES, L
from solver import ALPHABET as ABC

OUT = Path('results/work/W627')
BULK = Path('generated/work_W627')
MENU = list(itertools.product(('book_s_a','tripping_extreme'),range(5),(1,-1),(1,-1),'CP'))
SEEDS = ['eyespot_'+c for c in 'abcde']
def route(key):
    d,o,r,s,f = key
    return [(ord(c)+o)%5 for c in d[::r]]

def fifo(src,key,encrypt=False):
    a = route(key)
    qs = [deque(ord(c)%83 for c in word[::key[3]]) for word in SEEDS]
    dst = []
    for t,x in enumerate(src):
        q = qs[a[t%len(a)]]
        k = q.popleft()
        y = (x+k if encrypt else x-k)%83
        dst.append(y)
        q.append(y if (key[4]=='C')==encrypt else x)
    return bytes(dst),list(map(list,qs))

def ring(src,key,encrypt=False):
    d,o,r,s,f = key
    tape = [v%83 for ch in range(97,102) for v in b'eyespot_'+bytes([ch])]
    heads = [0 if s==1 else 8]*5
    use = [0]*5
    out = bytearray()
    for i,b in enumerate(src):
        j = (ord(d[(i if r==1 else ~i)%len(d)])%5+o)%5
        use[j]+=1
        h = 9*j+heads[j]
        if encrypt:
            p,c = b,(b+tape[h])%83
        else:
            c,p = b,(83+b-tape[h])%83
        tape[h] = c if f=='C' else p
        heads[j] = (heads[j]+s)%9
        out.append(c if encrypt else p)
    state = [[tape[9*j+(h+k*s)%9] for k in range(9)] for j,h in enumerate(heads)]
    return bytes(out),state,use

def verify(src,key,encrypt):
    dst,state = fifo(src,key,encrypt)
    out,final,counts = ring(src,key,encrypt)
    assert (out,final)==(dst,state)
    assert ring(dst,key,not encrypt)==(src,state,counts)
    assert fifo(dst,key,not encrypt)==(src,state)
    for j,n in enumerate(counts):
        if not n:
            assert state[j]==[ord(c)%83 for c in SEEDS[j][::key[3]]]
    return dst,counts

def books():
    # W579 sun.books, without numpy dependency
    for lang,book in [('EN','english_pg5186'),('FI','finnish_pg7000')]:
        v = Path(f'data/reference_texts/kalevala_{book}.txt').read_text(encoding='utf-8-sig')
        if lang == 'EN':
            parts = re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*$',v.split('\nEPILOGUE\n')[0])[1:]
            parts = [x.lstrip().split('\n',1)[1] for x in parts]
        else:
            parts = re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',
                             v.split('\n*** END OF THE PROJECT GUTENBERG')[0])[1:]
        assert len(parts)==50
        yield [bytes(ABC.index(c) for c in unicodedata.normalize('NFC',p).upper()
                     if c in ABC[:29]) for p in parts]

def controls():
    counts = Counter()
    for book in books():
        for key in MENU:
            for src in [bytes(range(83))*3]+[x[:n-1] for x,n in zip(book,L)]:
                wire,_ = verify(src,key,True)
                i = len(src)//2
                damaged = wire[:i]+bytes([(wire[i]+1)%83])+wire[i+1:]
                p,_ = verify(damaged,key,False)
                assert p[:i]==src[:i] and p[i]!=src[i]
                counts[sum(x!=y for x,y in zip(p,src))]+=1
    return counts

def draw(rows,i,arm='N'):
    rng = random.Random(int(hashlib.sha256(f'W627|{arm}|{i}'.encode()).hexdigest(),16))
    for row in rows:
        while True:
            x = list(row)
            rng.shuffle(x)
            if all(a!=b for a,b in zip([66]+x,x)):
                yield bytes(x)
                break

def score(packet):
    return max((len(run) for p in packet for run in re.findall(b'[\x00-\x1d]+',p)),default=0)

def render(packet):
    return '\n'.join(''.join(ABC[x] for x in p) for p in packet)

def fast(row,key):
    # Nine visits back, with no queue objects.
    d,o,r,s,f = key
    lanes = [[] for _ in range(5)]
    out = bytearray(len(row))
    for t,j in zip(range(len(row)),itertools.cycle(route(key))):
        lane = lanes[j]
        k = (ord(SEEDS[j][::s][len(lane)]) if len(lane)<9 else
             (row if f=='C' else out)[lane[-9]])
        out[t] = (row[t]-k)%83
        lane.append(t)
    return bytes(out)

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    BULK.mkdir(parents=True,exist_ok=True)
    start = time.perf_counter()
    damage = controls()
    frames = list(load().values())
    assert all(v[0]==66 for v in frames)
    rows = [bytes(v[1:]) for v in frames]
    raw = json.loads(Path('data/derived/messages.json').read_text())['messages']
    chart = sorted({x for m in raw.values() for x in m['values'][1:]})
    assert chart==list(range(83))
    records,seen,reads = [],{},[]
    for idx,key in enumerate(MENU):
        packet,trace = zip(*(verify(row,key,False) for row in rows))
        assert packet==tuple(fast(row,key) for row in rows)
        for p,m in zip(packet,raw.values()):
            assert m['values'][:2]+[chart[x] for x in ring(p,key,True)[0]]==m['values']
        if packet not in seen:
            seen[packet] = idx
            reads.append(f'#{idx}\n'+render(packet))
        records.append(dict(key=key,route=route(key),visits=trace,unused=sorted(set(range(5))-set(route(key))),
                            first=seen[packet],score=score(packet),letters=[sum(x<30 for x in p) for p in packet]))
    peak = max(x['score'] for x in records)
    null,top = [],-1
    for i in range(199):
        sample = list(draw(rows,i))
        scores = []
        for j,key in enumerate(MENU):
            packet = tuple(fast(row,key) for row in sample)
            k = score(packet)
            scores.append(k)
            if k>top:
                top,win,read = k,(i,j),render(packet)
        null.append(max(scores))
    reads.append(f'N {win}\n'+read)
    data = ('\n'.join(reads)+'\n').encode()
    (BULK/'reads.txt').write_bytes(data)
    summary = dict(peak=peak,winners=[i for i,x in enumerate(records) if x['score']==peak],
                   distinct=len(seen),null_hist=Counter(null),best_null=win,
                   p=(1+sum(x>=peak for x in null))/200,damage=damage,
                   bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),seconds=time.perf_counter()-start)
    print(summary)
    (OUT/'trial.json').write_text(json.dumps(dict(summary=summary,records=records,null=null))+'\n')

if __name__=='__main__':
    run()

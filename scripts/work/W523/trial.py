"""Run from repo root with python3 -B."""
import csv, hashlib, json, random, re, sys, time
from pathlib import Path
sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W523')
HEAD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ABC = (HEAD + ''.join(chr(i) for i in range(32,127) if chr(i) not in HEAD))[:83]
KEY = 'WIZARDPHYSICS'
DECK = list(dict.fromkeys([ABC.index(c) for c in KEY]+list(range(83))))
MENU = [(w,b,m) for w in ('WASD','DSAW') for b in (False,True)
        for m in (True,False)]+[('',True,True)]

def inputs():
    data = corpus.load()
    rows = {name:[] for name in corpus.NAMES}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            rows[r['message']].append(r)
    raw = []
    for name,rs in rows.items():
        ts = corpus.triangles(data[name]['rows'])
        assert ts == data[name]['trigrams'] and len(ts)==len(rs)
        for t,r in zip(ts,rs):
            assert all(str(t[k])==r[k] for k in ('index','value','type','row_pair'))
            assert ''.join(map(str,t['digits']))==r['digits_base5']
        raw.append([int(r['value']) for r in rs])
    chart = sorted({v for row in raw for v in row[1:]})
    assert len(chart)==83 and all(r[1]==66 and legal(r) for r in raw)
    return raw,chart,[[chart.index(v) for v in r[2:]] for r in raw]

def legal(seq):
    return all(x!=y for x,y in zip(seq,seq[1:]))

def direct(seq,arm,enc=False,deck=DECK):
    w,b,m = arm
    d = deck.copy()
    out = []
    for i,x in enumerate(seq):
        for op in (w if b else w[i%len(w)]):
            if op=='W': d.append(d.pop(0))
            if op=='S': d.insert(0,d.pop())
            if op=='A': d[0],d[1] = d[1],d[0]
            if op=='D': d.reverse()
        p = x if enc else d.index(x)
        out.append(d[p] if enc else p)
        if m: d.insert(0,d.pop(p))
    return out

# Each byte is the position of a card. Translate all positions simultaneously.
def table(f):
    return bytes(f(i) if i<83 else i for i in range(256))
OPS = dict(W=table(lambda i:(i-1)%83), S=table(lambda i:(i+1)%83),
           A=table(lambda i:1-i if i<2 else i), D=table(lambda i:82-i))
MTF = [table(lambda i:0 if i==p else i+(i<p)) for p in range(83)]
def inverse(seq,arm,enc=False):
    word,block,move = arm
    order = 'WIZARDPHYSC'
    pos = bytes(order.index(c) if c in order else len(order)+sum(a not in order for a in ABC[:i])
                for i,c in enumerate(ABC))
    out = []
    phase = 0
    for v in seq:
        for _ in range(len(word) if block else 1):
            pos = pos.translate(OPS[word[phase]])
            phase = (phase+1)%len(word)
        out.append(pos.index(v) if enc else pos[v])
        if move: pos = pos.translate(MTF[v if enc else pos[v]])
    return out

def verse(book,start):
    s = Path('data/reference_texts/kalevala_'+book+'.txt').read_text()
    return re.sub('[^A-ZÅÄÖ]+',' ',s[s.index(start):].upper())[:240]

def plants(arms):
    texts = [verse('english_pg5186','In primeval times'),verse('finnish_pg7000','Mieleni minun'),ABC]
    for text in texts:
        p = list(map(ABC.index,text))
        for arm in arms:
            c = direct(p,arm,True)
            assert c==inverse(p,arm,True) and direct(c,arm)==inverse(c,arm)==p
    return [len(x) for x in texts]

def shuffle(payload,marker,case,prefix=0,tag='N'):
    rng = random.Random(int.from_bytes(hashlib.sha256(f'W523|{tag}|{case}'.encode()).digest(),'big'))
    out = []
    for r in payload:
        while True:
            x = r[:prefix]+rng.sample(r[prefix:],len(r)-prefix)
            if legal([marker]+x):
                out.append(x)
                break
    return out

def influence(row,marker,a,p):
    total = downstream = 0
    for i,v in enumerate(row):
        s = row.copy()
        for inc in range(1,83):
            s[i] = (v+inc)%83
            if legal([marker]+s): break
        q = direct(s,a)
        assert inverse(s,a)==q and q[:i]==p[:i] and q[i]!=p[i]
        n = sum(x!=y for x,y in zip(q,p))
        total += n
        downstream += n>1
    return total,downstream

def score(t):
    return max(map(len,re.findall('[A-Za-zÅÄÖ ]+',t)),default=0)

def run():
    Path('generated/work_W523').mkdir(parents=True,exist_ok=True)
    t0 = time.perf_counter()
    res = dict(menu=MENU,plants=plants(MENU))
    raw,chart,payload = inputs()
    res.update(frames=[r[:2] for r in raw],lengths=list(map(len,payload)),influence=[])
    nulls = []
    best = -1
    for case in range(-1,99):
        packet = payload if case<0 else shuffle(payload,chart.index(66),case)
        scores,outputs = [],[]
        for a in MENU:
            lines,counts = [],[]
            for r,c in zip(raw,packet):
                p = direct(c,a)
                assert p==inverse(c,a)
                assert direct(p,a,True)==inverse(p,a,True)==c
                if case<0:
                    assert [r[0],66]+[chart[v] for v in inverse(p,a,True)]==r
                    counts.append(influence(c,chart.index(66),a,p))
                lines.append(''.join(ABC[i] for i in p))
            if case<0: res['influence'].append(list(map(sum,zip(*counts))))
            scores.append(list(map(score,lines)))
            outputs.append(lines)
        peak = max(map(max,scores))
        idx = list(map(max,scores)).index(peak)
        if case<0:
            res.update(eye=scores,unique=len(set(map(tuple,outputs))),peak=peak)
            read = outputs
        else:
            nulls.append(list(map(max,scores)))
            if peak>best:
                best = peak
                res.update(best=[case,idx,scores[idx].index(peak),peak])
                strongest = outputs[idx]
    res.update(nulls=nulls,ge=sum(max(row)>=res['peak'] for row in nulls))
    with Path('generated/work_W523/read.txt').open('w') as f:
        for i,lines in enumerate(read+[strongest]):
            print(i,*lines,sep='\n',file=f)
    res['seconds'] = time.perf_counter()-t0
    (OUT/'trial.json').write_text(json.dumps(res,indent=1)+'\n')
    print({k:v for k,v in res.items() if k!='nulls'})
if __name__=='__main__': run()

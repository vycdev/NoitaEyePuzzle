"""Run from repo root with python3 -B."""
import hashlib, json, random, re, sys, unicodedata
from collections import Counter, defaultdict
from itertools import accumulate, combinations
from pathlib import Path
sys.path.insert(0,'scripts/work/W532')
import prepare

D=Path('generated/work_W547')
O=Path('results/work/W547')
N=prepare.names
LANG=['EN','FI']
SC=['complete','untouched','inclusive']
def rng(arm,case):
    return random.Random(int.from_bytes(hashlib.sha256(f'W547|{arm}|{case}'.encode()).digest(),'big'))

def books():
    result={}
    for item in reversed(json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text())):
        blob=Path(item['path']).read_bytes()
        assert hashlib.sha256(blob).hexdigest()==item['sha256']
        l=item['language'][:2].upper()
        text=unicodedata.normalize('NFC',blob.decode('utf-8-sig')).replace('\r','')
        stop='\nEPILOGUE\n' if l=='EN' else '*** END OF'
        sections=re.split(r'(?m)^RUNE [IVXL]+\. *$' if l=='EN' else r'(?m)^ +\w+ runo *$',text.split(stop)[0])[1:]
        runs=[]
        for section in sections:
            lines=[s.strip() for s in section.splitlines() if s.strip() and s.strip() not in ('BOOK II','* * *')]
            lines=lines[int(l=='EN'):]
            words=[re.findall(r'[^\W\d_]+',line.upper()) for line in lines]
            assert all(words) and all(w.isalpha() for line in words for w in line)
            runs.append(words)
        assert len(runs)==50
        result[l]=runs
    return result

def inputs():
    chart,y=prepare.eyes()
    data=prepare.corpus.load()
    layout=json.loads(Path('results/rowlayout_1824_20261126/LAYOUT.json').read_text())['messages']
    out=[]
    for p,name in enumerate(prepare.corpus.NAMES):
        m=data[name]
        r=layout[name]
        assert list(map(len,m['rows']))==r['row_widths']
        cuts=[0]
        for j,pair in enumerate(r['pairs']):
            ids=[t['index'] for t in m['trigrams'] if t['row_pair']==j]
            a,b=pair['full_interval']
            assert ids==list(range(a,b)) and pair['rows']==[2*j,2*j+1]
            assert pair['body_interval']==[max(0,a-1),b-1] and max(0,a-2)==cuts[-1]
            assert (b-a==26)==(r['row_widths'][2*j:2*j+2]==[39,39])
            cuts.append(b-2)
        assert cuts[-1]==len(y[p])
        for j in range(len(cuts)-3):
            shape=tuple(b-a for a,b in zip(cuts[j:j+3],cuts[j+1:j+4]))
            scopes=[s for s,ok in zip(SC,[shape[-1]==26,min(shape)==26,True]) if ok]
            out.append((p,j,cuts[j],shape,scopes))
    return chart.index(66),y,out

def codes(words,k):
    return [(w[0],w[-k:]) for w in words]

def canon(x):
    d={}
    return bytes(d.setdefault(v,len(d)) for v in x)

def ties(x):
    seen=defaultdict(list)
    eq=set()
    for j,v in enumerate(x):
        eq.update((j,i) for i in seen[v])
        seen[v].append(j)
    return eq

def pack(runs,shape):
    for r,lines in enumerate(runs,1):
        totals=list(accumulate(map(len,lines),initial=0))
        ix=dict(zip(totals,range(len(totals))))
        for a in range(len(lines)):
            ends=[a]
            for w in shape:
                b=ends[-1]
                n=0
                while b<len(lines) and n<w:
                    n+=len(lines[b])
                    b+=1
                if n!=w:break
                ends.append(b)
            replay=[ix.get(t) for t in accumulate(shape,initial=totals[a])]
            assert (len(ends)==4)==(None not in replay)
            if len(ends)==4:
                assert ends==replay
                yield r,ends,lines[a:ends[-1]]

def legal(x,head):
    return x[0]!=head and all(a!=b for a,b in zip(x,x[1:]))

def draws(y,head,B=999):
    yield y,0
    for b in range(1,B+1):
        g=rng('N1',b)
        count=0
        z=[]
        for row in y:
            while True:
                count+=1
                x=row.copy()
                g.shuffle(x)
                if legal(x,head):break
            z.append(x)
        yield z,count

def receipt(path):
    return dict(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def save(name,info):
    (O/name).write_text(json.dumps(info,indent=1)+'\n')

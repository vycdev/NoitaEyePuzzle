"""Finite W649 switch menu. Run from repository root with python -B."""
import csv
import hashlib
import itertools as it
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata

sys.path.insert(0, 'scripts')
import corpus
from work.W060.solver import ALPHABET, LENGTHS

OUT = Path('results/work/W649')
WORD = 'BACKGROUND'
KEYS = [''.join(k) for k in it.product('FB','PRV','ML','CS')]
R = range(83)
LETTERS = ''.join(c for c in ALPHABET if c.isalpha() or c==' ')
RUN = re.compile('[' + LETTERS + ']+')
NAMES = ['E1','W1','E2','W2','E3','W3','E4','W4','E5']


def eyes():
    messages = corpus.load()
    raw = []
    with open('data/derived/trigrams.csv') as f:
        reader = csv.DictReader(f)
        for name in corpus.NAMES:
            msg = messages[name]
            rows = msg['rows']
            tri = corpus.triangles(rows)
            assert tri == msg['trigrams']
            nums = []
            for p in range(len(rows)//2):
                a,b = rows[2*p:2*p+2]
                for h in range((len(a)+len(b))//3):
                    k = h//2*3
                    digits = ([a[k],a[k+1],b[k]] if h%2==0
                              else [b[k+2],b[k+1],a[k+2]])
                    s = ''.join(map(str,digits))
                    row = next(reader)
                    assert list(row.values()) == [name,str(len(nums)),str(p),
                        ('up','down')[h%2],s,str(int(s,5))]
                    nums.append(int(s,5))
            assert nums == msg['values'] == [x['value'] for x in tri]
            assert nums[1]==66
            raw.append(nums)
        assert next(reader,None) is None
    chart = sorted({v for row in raw for v in row[1:]})
    assert len(chart)==83 and tuple(len(x)-1 for x in raw)==LENGTHS
    bodies = [[chart.index(x) for x in row[2:]] for row in raw]
    assert all(legal(row,chart.index(66)) for row in bodies)

    def verify(packet):
        assert len(packet)==len(raw)==len(corpus.NAMES)
        for name,nums,data in zip(corpus.NAMES,raw,packet):
            wire = nums[:2]+[chart[x] for x in data]
            assert wire==nums
            msg=messages[name]
            rows=[[-1]*len(r) for r in msg['rows']]
            assert len(msg["trigrams"])==len(wire)
            for t,x in zip(msg['trigrams'],wire):
                for i,j in reversed(t['coordinates']):
                    x,rows[i][j]=divmod(x,5)
                assert not x
            assert rows==msg['rows']
    return bodies, chart.index(66), verify


def books():
    for lang,book in [('EN','english_pg5186'),('FI','finnish_pg7000')]:
        text=Path('data/reference_texts/kalevala_'+book+'.txt').read_text('utf-8-sig')
        if lang=='EN':
            parts=re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*$',text.split('\nEPILOGUE\n')[0])[1:]
            parts=[s.lstrip().split('\n',1)[1] for s in parts]
        else:
            parts=re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',
                           text.split('\n*** END OF THE PROJECT GUTENBERG')[0])[1:]
        assert len(parts)==50
        yield lang, [[ALPHABET.index(c) for c in ' '.join(re.findall(
            '[A-Z]+' if lang=='EN' else '[A-ZÅÄÖ]+',unicodedata.normalize('NFC',s).upper()))]
                     for s in parts]


def walk(x,mask,rank,inv=False):
    while True:
        bits=list(format(x,'07b'))
        if rank=='L':
            bits.reverse()
        for j in (range(4,-1,-1) if inv else range(5)):
            if mask[j]=='1':
                bits[j],bits[j+2]=bits[j+2],bits[j]
        x=int(''.join(bits[::1 if rank=='M' else -1]),2)
        if x<83:
            return x


def cycles(m,rank):
    # Forward only, with bitwise XOR. Delete out-of-range vertices orbit by orbit.
    todo=set(range(128))
    f=[None]*83
    profile=[]
    while todo:
        orbit=[]
        x=min(todo)
        while x in todo:
            todo.remove(x)
            orbit.append(x)
            for j in range(5):
                if m & (16>>j):
                    a,b=(6-j,4-j) if rank=='M' else (j,j+2)
                    if ((x>>a)^(x>>b))&1:
                        x^=(1<<a)|(1<<b)
        assert x==orbit[0]
        low=[u for u in orbit if u<83]
        profile.append((len(orbit),len(low)))
        for u,v in zip(low,low[1:]+low[:1]):
            f[u]=v
    assert sorted(f)==list(R)
    return f,profile


def audit():
    stats=[]
    for m,rank in it.product(range(32),'ML'):
        f,p=cycles(m,rank)
        mask=format(m,'05b')
        for x in R:
            assert walk(x,mask,rank)==f[x] and walk(f[x],mask,rank,True)==x
        stats.append([m,rank,len(p),sum(a!=b and b>0 for a,b in p),max(a for a,b in p)])
    return stats


def tables(key):
    d,b,r,s=key
    word=WORD if d=='F' else WORD[::-1]
    masks=[format(ord(c)-64,'05b')[::1 if b=='P' else -1] for c in word]
    adds=[int(mask,2) if b=='V' else ord(c)-64 for c,mask in zip(word,masks)]
    direct=[[walk(x,mask,r,True) for x in R] for mask in masks]
    other=[]
    for c in word:
        v=' ABCDEFGHIJKLMNOPQRSTUVWXYZ'.index(c)
        rev=sum(((v>>i)&1)<<(4-i) for i in range(5))
        other.append((cycles(v if b=='P' else rev,r)[0],rev if b=='V' else v))
    enc,dec,alt=[],[],[]
    acc=0
    for t in range(max(LENGTHS)-1):
        a=t%10
        acc+=adds[a]
        shift=adds[a] if s=='C' else acc
        dec.append([direct[a][(y-shift)%83] for y in R])
        f,val=other[a]
        if s=='S':
            val=(t//10)*sum(v for _,v in other)+sum(v for _,v in other[:a+1])
        enc.append([(x+val)%83 for x in f])
        alt.append([enc[t].index(y) for y in R])
    assert dec==alt
    return enc,dec,alt


def apply(packet,tab):
    return [[tab[i][v] for i,v in enumerate(row)] for row in packet]


def legal(row,head):
    return head!=row[0] and all(x!=y for x,y in zip(row,row[1:]))


def draw(packet,head,i,arm='N',fixed=None):
    rng=random.Random(int.from_bytes(hashlib.sha256(f'W649|{arm}|{i}'.encode()).digest(),'big'))
    out=[]
    for n,row in enumerate(packet):
        free=[t for t in range(len(row)) if fixed is None or t not in fixed[n]]
        while True:
            new=row[:]
            vals=[row[t] for t in free]
            rng.shuffle(vals)
            for j,x in zip(free,vals):
                new[j]=x
            if legal(new,head):
                assert sorted(new)==sorted(row)
                out.append(new)
                break
    return out


def evaluate(packet,key,tabs,verify=None):
    enc,dec,alt=tabs
    plain=apply(packet,dec)
    lines=[''.join(map(ALPHABET.__getitem__,row)) for row in plain]
    best=max(((len(m[0]),NAMES[i],m.start(),m[0]) for i,line in enumerate(lines)
              for m in RUN.finditer(line)),key=lambda a:a[0])
    count=0
    for row in packet:
        streak=0
        for t,y in enumerate(row):
            c=ALPHABET[alt[t][y]]
            streak=streak+1 if c==' ' or c.isalpha() else 0
            count=max(streak,count)
    assert count==best[0]
    if verify:
        assert plain==apply(packet,alt)
        verify(apply(plain,enc))
    return dict(key=key,best=best,lines=lines)


def main():
    start=time.perf_counter()
    stats=audit()
    tabs={key:tables(key) for key in KEYS}
    for lang,poems in books():
        sample=[poem[:n-1] for n,poem in zip(LENGTHS,poems)]
        for enc,dec,alt in tabs.values():
            wire=apply(sample,enc)
            assert apply(wire,dec)==apply(wire,alt)==sample
            for row in wire:
                row[len(row)//2]=(row[len(row)//2]+1)%83
            for src,dst in zip(sample,apply(wire,dec)):
                assert [i for i,(x,y) in enumerate(zip(src,dst)) if x!=y]==[len(src)//2]
    packet,head,verify=eyes()
    actual=[evaluate(packet,k,tabs[k],verify) for k in KEYS]
    score=lambda v:v['best'][0]
    winner=max(actual,key=score)
    null=[]
    for i in range(1,200):
        fake=draw(packet,head,i)
        top=max((evaluate(fake,k,tabs[k]) for k in KEYS),key=score)
        top['rep']=i
        null.append(top)
    control=max(null,key=score)
    maxima=list(map(score,null))
    p=(1+sum(x>=score(winner) for x in maxima))/200
    print(ALPHABET,winner['key'],winner['best'],p,control['rep'],control['key'],control['best'])
    receipt=dict(actual=actual,control=control,maxima=maxima,p=p,cycles=stats,
                 seconds=time.perf_counter()-start)
    (OUT/'screen.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=1)+'\n')

if __name__=='__main__':
    main()

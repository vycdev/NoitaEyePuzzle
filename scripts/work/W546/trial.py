"""Run python3 -B scripts/work/W546/trial.py from repository root."""
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata
from fractions import Fraction

sys.path[:0] = ['scripts', 'scripts/work/W060']
import corpus
from solver import ALPHABET as A, LENGTHS

OUT = Path('results/work/W546')
WORDS = ('MUISTIINPANOT', 'LUONNOSKIRJA')
MENU = list(itertools.product([False, True], [False, True], [1, -1]))
LABEL = ['FR'[r]+'MS'[s]+('+' if d==1 else '-') for r,s,d in MENU]
RUN = re.compile('[A-ZÅÄÖa-o ]+')
assert A == 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ' + ''.join(chr(i) for i in range(33,112) if not 65<=i<=90)


def inputs():
    data = corpus.load()
    packet = []
    with open('data/derived/trigrams.csv') as f:
        rows = csv.reader(f)
        next(rows)
        for name,n in zip(corpus.NAMES,LENGTHS):
            m = data[name]
            assert m['trigrams']==corpus.triangles(m['rows'])
            wire = []
            for j,(top,bot) in enumerate(zip(m['rows'][::2],m['rows'][1::2])):
                # Walk physical columns in triples and separate the two faces.
                for k in range(0,len(top),3):
                    a,b = top[k:k+3],bot[k:k+3]
                    for face,digits in [('up',a[:2]+b[:1]),('down',b[1:][::-1]+a[2:])]:
                        if not digits:
                            continue
                        ds = ''.join(map(str,digits))
                        v = int(ds,5)
                        assert len(ds)==3 and next(rows)==[name,str(len(wire)),str(j),face,ds,str(v)]
                        wire.append(v)
            assert wire==m['values']==[x['value'] for x in m['trigrams']]
            assert len(wire)==n+1 and wire[1]==66 and legal(wire[2:])
            packet.append(wire)
        assert next(rows,None) is None
    assert sorted({x for w in packet for x in w[1:]})==list(range(83))
    return packet


def merge():
    i=j=1
    while i<=81 or j<=146:
        if i*146<=j*81:
            yield 0,i
            i+=1
        else:
            yield 1,j
            j+=1


def stream(setting,n):
    reverse,swap,sign = setting
    pages = list(merge())
    cursors = [itertools.cycle(WORDS[i^swap]) for i in range(2)]
    events = itertools.cycle(pages[::-1] if reverse else pages)
    return [sign*(page+A.index(next(cursors[src]))) for src,page in itertools.islice(events,n)]


def replay(setting,n):
    reverse,swap,sign = setting
    counts = [81,146]
    events = sorted((Fraction(p,c),i,p) for i,c in enumerate(counts) for p in range(1,c+1))
    assert [(i,p) for _,i,p in events]==list(merge())
    if reverse:
        events.reverse()
    words = WORDS[::-1] if swap else WORDS
    result = []
    for t in range(n):
        turns,pos = divmod(t,227)
        _,src,page = events[pos]
        idx = turns*counts[src]+(counts[src]-page if reverse else page-1)
        result.append(sign*(ord(words[src][idx%len(words[src])])-65+page))
    return result


def decode(w,k):
    assert len(k)>=len(w)-2
    return ''.join(A[(x+y)%83] for x,y in zip(w[2:],k))


def encode(head,text,k):
    assert len(k)>=len(text)
    return head+[(A.index(ch)-k[i])%83 for i,ch in enumerate(text)]


def verse():
    for book,start in [('english_pg5186','In primeval times, a maiden,'),
                       ('finnish_pg7000','Mieleni minun tekevi,')]:
        raw = Path('data/reference_texts/kalevala_'+book+'.txt').read_text()
        text = unicodedata.normalize('NFC',raw[raw.index(start):]).upper()
        letters = ''.join(x for x in text if x.isalpha())
        assert set(letters[:454])<=set(A[:29])
        yield letters[:454]


def plants():
    texts = [A,*verse()]
    for m in MENU:
        k,h = stream(m,454),replay(m,454)
        assert k==h
        for t in texts:
            w = encode([50,66],t,h)
            assert decode(w,k)==t
            if len(t)==454:
                w[229]=(w[229]+1)%83
                assert [i for i,(a,b) in enumerate(zip(t,decode(w,k))) if a!=b]==[227]
                assert w!=encode([50,66],t,h)


def legal(x):
    return x[0]!=66 and all(a!=b for a,b in zip(x,x[1:]))


def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W546|{arm}|{i}'.encode()).digest(),'big'))


def null(packet,i):
    r = rng('N',i)
    out = []
    for w in packet:
        while True:
            x = w[2:]
            r.shuffle(x)
            if legal(x):
                break
        assert sorted(x)==sorted(w[2:])
        out.append(w[:2]+x)
    return out


def score(texts):
    return max(([len(m[0]),j,m.start(),m[0]] for j,t in enumerate(texts)
                for m in RUN.finditer(t)),key=lambda x:x[0],default=[0,0,0,''])


def evaluate(packet,keys):
    readings = [[decode(w,k) for w in packet] for k,h in keys]
    for texts,(k,h) in zip(readings,keys):
        assert [encode(w[:2],t,h) for w,t in zip(packet,texts)]==packet
    scores = [score(t) for t in readings]
    idx = max(range(len(scores)),key=lambda j:scores[j][0])
    return readings,scores,idx


def main():
    before = time.perf_counter()
    plants()
    keys = [(stream(m,135),replay(m,135)) for m in MENU]
    packet = inputs()
    actual,scores,idx = evaluate(packet,keys)
    maxima = []
    for i in range(199):
        outputs,sc,j = evaluate(null(packet,i),keys)
        v = sc[j][0]
        if not maxima or v>max(maxima):
            best = [i,LABEL[j],sc[j],outputs[j]]
        maxima.append(v)
    p = (1+sum(v>=scores[idx][0] for v in maxima))/200
    record = dict(scores=dict(zip(LABEL,scores)),winner=LABEL[idx],maxima=maxima,p=p,
                  strongest=best,outputs=dict(zip(LABEL,actual)))
    (OUT/'trial.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(scores, p, best[:3], time.perf_counter()-before)
    for name,texts in list(zip(LABEL,actual))+[('null',best[-1])]:
        print(name,*texts,sep='\n')


if __name__=='__main__':
    main()

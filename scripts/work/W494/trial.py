"""From repo root: python3 -B scripts/work/W494/trial.py"""
import csv
import hashlib
import json
import random
import re
import sys
import time
import unicodedata
from pathlib import Path

sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W494')
HEAD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ABC = ''.join(dict.fromkeys(HEAD + ''.join(map(chr, range(32, 127)))))[:83]
LETTER = re.compile('[A-ZÅÄÖ a-o]+')
A = 'KORTITRIIMUJA'
B = 'EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE'
MENU = [x+y for x in ('AB','BA') for y in ('+','-','E')]
SIZES = [97,101,116,100,135,122,117,118,112]


def inputs():
    physical = corpus.load()
    packet = []
    with open('data/derived/trigrams.csv') as f:
        csv_rows = iter(csv.DictReader(f))
        for name, size in zip(corpus.NAMES, SIZES):
            m = physical[name]
            rows = m['rows']
            assert m['trigrams'] == corpus.triangles(rows)
            raw = []
            for r in range(0,len(rows),2):
                top, bottom = rows[r:r+2]
                # Consume the leftmost two top and one bottom, then vice versa.
                while top or bottom:
                    digits = top[:2] + bottom[:1]
                    top, bottom = top[2:], bottom[1:]
                    raw.append(digits)
                    if top or bottom:
                        raw.append(bottom[1::-1] + top[:1])
                        top, bottom = top[1:], bottom[2:]
            assert len(raw) == size+2 == len(m['trigrams'])
            for i, d in enumerate(raw):
                row = next(csv_rows)
                digits = ''.join(map(str,d))
                t = m['trigrams'][i]
                assert len(d)==3 and d==t['digits']
                assert row == dict(message=name, index=str(i), row_pair=str(t['row_pair']),
                                   type=t['type'], digits_base5=digits, value=str(int(digits,5)))
                assert int(digits,5)==m['values'][i]==t['value']
            seq = m['values']
            assert seq[1]==66 and clean(seq[2:])
            packet.append(seq)
        assert next(csv_rows,None) is None
    assert sorted(set(j for s in packet for j in s[1:])) == list(range(83))
    return packet


def clean(seq):
    return seq[0]!=66 and all(a!=b for a,b in zip(seq,seq[1:]))


def shuffle(packet, case, tag='N'):
    digest = hashlib.sha256(f'W494|{tag}|{case}'.encode()).digest()
    rng = random.Random(int.from_bytes(digest,'big'))
    out = []
    for s in packet:
        while True:
            x = s[2:]
            rng.shuffle(x)
            if clean(x):
                break
        assert sorted(x)==sorted(s[2:])
        out.append(s[:2]+x)
    return out


def params(arm,b=B):
    seed,key = (A,b) if arm[0]=='A' else (b,A)
    return seed, key[::-1] if arm[-1]=='-' else key


def decode(seq, arm, b=B, trace=None):
    seed,key = params(arm,b)
    deck = list(dict.fromkeys(seed+ABC))
    text = []
    for i,j in enumerate(seq):
        c = deck.pop(j)
        text.append(c)
        dest = 82 if arm[-1]=='E' else (j+1+ABC.index(key[i%len(key)]))%83
        deck.insert(dest,c)
        if trace is not None:
            trace.append(''.join(deck))
    return ''.join(text)


def inverse(text, arm, b=B):
    # Independent symbol -> current position, closed interval shifts.
    alpha = HEAD + ''.join(chr(i) for i in range(33,112) if not 65<=i<=90)
    assert alpha==ABC
    title = 'KORTIT RIIMUJA'.replace(' ','')
    phrase = 'EI VÄLTTÄMÄTTÄ TIEDÄ MITÄ TULEE'.replace(' ','')
    assert phrase==B
    if b!=B:
        phrase = phrase.replace('TULEE','TEKEE')
        assert phrase==b
    start,stream = (phrase,title) if arm[0]=='B' else (title,phrase)
    order = sorted(alpha,key=(start+alpha).index)
    pos = {c:i for i,c in enumerate(order)}
    cipher = []
    for t,ch in enumerate(text):
        p = pos[ch]
        cipher.append(p)
        k = t%len(stream)
        step = stream[-1-k] if arm[2]=='-' else stream[k]
        q = p+alpha.index(step)+1
        if q>=83:
            q-=83
        if arm[2]=='E':
            q=82
        for c,h in pos.items():
            pos[c] += int(q<=h<p) - int(p<h<=q)
        pos[ch]=q
    return cipher


def verse():
    for path,line,prefix in [('english_pg5186',1242,'In primeval'),('finnish_pg7000',98,'Mieleni')]:
        lines = Path(f'data/reference_texts/kalevala_{path}.txt').read_text().splitlines()
        assert lines[line-1].strip().startswith(prefix)
        text = unicodedata.normalize('NFC',' '.join(lines[line-1:])).upper()
        text = ' '.join(''.join(c for c in text if c in HEAD).split())
        for size in SIZES:
            yield text[:size]
            text=text[size:]


def check(arm,b=B):
    for text in list(verse())+[ABC]:
        x=inverse(text,arm,b)
        assert decode(x,arm,b)==text
        i=len(x)//2
        y=x.copy()
        y[i]=(x[i]+1)%83
        broken=decode(y,arm,b)
        assert broken[:i]==text[:i] and broken[i]!=text[i] and inverse(broken,arm,b)==y!=x
    x=list(range(83))
    assert inverse(decode(x,arm,b),arm,b)==x


def grade(packet,menu=MENU,b=B,replay=False):
    runs=[]
    readings={}
    for arm in menu:
        texts=[]
        for panel,s in enumerate(packet):
            text=decode(s[2:],arm,b)
            if replay:
                assert [s[0],66]+inverse(text,arm,b)==s
            texts.append(text)
            for match in LETTER.finditer(text):
                runs.append((match.end()-match.start(),arm,panel,match.start()))
        readings[arm]=texts
    return max(runs,key=lambda r:r[0]),readings


def first(x,y):
    return next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b),None)


def comparisons(packet,readings,b=B):
    out={}
    for base in ('AB','BA'):
        for ctl in ('-','E'):
            arms=[base+'+',base+ctl]
            rows=[]
            for panel,s in enumerate(packet):
                states=[[],[]]
                for a,trace in zip(arms,states):
                    assert decode(s[2:],a,b,trace)==readings[a][panel]
                x,y=[readings[a][panel] for a in arms]
                rows.append([first(*states),first(x,y),sum(u!=v for u,v in zip(x,y))])
            out[arms[1]]=rows
    return out


def main():
    start=time.perf_counter()
    for arm in MENU:
        check(arm)
    packet=inputs()
    winner,readings=grade(packet,replay=True)
    stats=[]
    for case in range(99):
        score,_=grade(shuffle(packet,case))
        stats.append(score)
    best=max(range(99),key=lambda i:stats[i][0])
    arm=stats[best][1]
    _,control=grade(shuffle(packet,best),[arm],replay=True)
    report=dict(winner=winner, nulls=stats, best=best,
                p=(1+sum(s[0]>=winner[0] for s in stats))/100,
                divergence=comparisons(packet,readings),
                readings=readings, strongest=control,
                seconds=time.perf_counter()-start)
    (OUT/'trial.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    print({k:v for k,v in report.items() if k not in ('nulls','readings','strongest')})
    for key,texts in list(readings.items())+list(control.items()):
        print(key,*texts,sep='\n')


if __name__=='__main__':
    main()

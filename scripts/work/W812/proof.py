"""Standalone 64-character exclusion. Run with python3 -B from repo root.
No project imports, no compiled helpers or result file needed.
"""
from pathlib import Path
import csv
import json
import re
import unicodedata
import sys
import time

assert __debug__
begin=time.process_time()
P=2147483647
raw=json.loads(Path('data/derived/messages.json').read_text())['messages']
names='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
glyphs={name:[] for name in names}
with open('data/derived/trigrams.csv') as f:
    for row in csv.DictReader(f):
        a,b,c=map(int,row['digits_base5'])
        z=glyphs[row['message']]
        assert len(z)==int(row['index'])
        z.append(25*a+5*b+c)
for name,z in glyphs.items():
    assert z==raw[name]['values'] and z[1:3]==[66,5]
book=Path('data/reference_texts/kalevala_finnish_pg7000.txt').read_text(encoding='utf-8')
book=re.sub('[^A-ZÅÄÖ]+',' ',unicodedata.normalize('NFC',book).upper()).strip()
alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
text=bytes(alphabet.index(x) for x in book)
offsets=[i for i in range(len(text)-63) if i==0 or text[i-1]==29]
assert len(offsets)==71536


def shuffle(n,state,steps):
    d=list(range(n))
    for k in range(steps):
        i=n-1-k
        state=state*16807%P
        j=(2*i*state+P)//(2*P)
        d[i],d[j]=d[j],d[i]
    return d,state


wide='--wide' in sys.argv
width=82 if wide else 30
both=[(6,9,0,1),(12,9,1,0),(20,82,0,0),(38,83,0,1),(46,83,1,1)]
both.append((28,82,1,0) if wide else (22,82,0,1))
for cid,steps,invert,spread in both:
    deck,s=shuffle(83,234899046,steps)
    assert s=={9:1465118639,82:278659395,83:1914101305}[steps]
    assert deck[74:]==[glyphs[name][0] for name in names]
    # Generous relaxation. Permit row 30 even after reset and
    # collisions between the column choices of different letters.
    cols=[0]*82
    for _ in range(31):
        q,s=shuffle(82,s,81)
        for j in range(width):
            h=82*j//30 if spread and not wide else j
            cols[q.index(h) if invert else q[h]]|=1<<j
    for name in ['east1','east4']:
        alphabet_subset=(('AEILNTÄ ' if name=='east1' else 'AEIKLNT ') if wide
                         else ('AILNS ' if name=='east1' else 'AEIN '))
        use=[a in alphabet_subset for a in alphabet]
        z=glyphs[name]
        for f in (1,3):
            prev=deck[0] if f==1 else z[2]
            masks=[]
            for g in z[f:f+64]:
                masks.append(cols[[h for h in deck if h!=prev].index(g)])
                prev=g
            longest=visits=0
            for i in offsets:
                d=[(1<<width)-1]*30
                for t,m in enumerate(masks):
                    letter=text[i+t]
                    if not use[letter]:
                        continue
                    d[letter]&=m
                    if not d[letter]:
                        longest=max(longest,t)
                        visits=max(visits,text.count(letter,i,i+t+1))
                        break
                else:
                    raise AssertionError('no local contradiction')
            print(cid+(f==3),name,longest,visits)
            if wide:
                # Any start, all letters. Reverse the direction of checks.
                for i in range(len(text)-63):
                    d=[(1<<width)-1]*30
                    for t in range(63,-1,-1):
                        a=text[i+t]
                        d[a]&=masks[t]
                        if not d[a]:
                            break
                    else:
                        raise AssertionError('no reversed contradiction')
print('CPU',time.process_time()-begin)

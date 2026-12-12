"""Run from repository root with python3 -B scripts/work/W535/deadline.py."""
import csv
from hashlib import sha256
from itertools import accumulate, product
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata

sys.path.insert(0, 'scripts/work/W060')
from solver import ALPHABET, HEAD, LENGTHS

OUT = Path('results/work/W535')
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
PHRASES = ['SALAINENDEADLINEHAKKEREILLE','TIEDOTPIILOTETAANSALAUKSENTAAKSE']
DATES = ['11102019','91020111','10112019']
MENU = list(product(PHRASES, (1,-1), DATES))
assert len(set(ALPHABET)) == len(ALPHABET) == 83


def inputs():
    source = json.loads(Path('data/derived/messages.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as file:
        records = list(csv.DictReader(file))
    frames, bodies = [], []
    for name, length in zip(NAMES, LENGTHS):
        msg = source[name]
        rows = msg['rows']
        assert len(rows) % 2 == 0
        data = [r for r in records if r['message']==name]
        assert len(data)==len(msg['trigrams'])==len(msg['values'])==length+1
        values = []
        for pair,(a,b) in enumerate(zip(rows[::2],rows[1::2])):
            assert len(a)-len(b) in (0,1) and len(a+b)%3==0
            for t in range(len(a+b)//3):
                x = 3*(t//2)
                digits = [b[x+2],b[x+1],a[x+2]] if t%2 else [a[x],a[x+1],b[x]]
                kind = 'down' if t%2 else 'up'
                s = ''.join(map(str,digits))
                v = int(s,5)
                i = len(values)
                obs = msg['trigrams'][i]
                assert (obs['digits'],obs['type'],obs['row_pair'],obs['index'],obs['value'])==(digits,kind,pair,i,v)
                assert data[i]==dict(message=name,index=str(i),row_pair=str(pair),type=kind,digits_base5=s,value=str(v))
                values.append(v)
        assert values == msg['values'] and values[1] == 66
        frames.append(values[:2])
        bodies.append(values[1:])
    assert len(records)==sum(LENGTHS)+9
    chart = sorted(set().union(*bodies))
    assert chart==list(range(83))
    payloads = [[chart.index(v) for v in b[1:]] for b in bodies]
    assert all(map(legal,payloads))
    return frames,payloads


def legal(row):
    return row[0]!=66 and all(a!=b for a,b in zip(row,row[1:]))


def translate(row, arm, decrypt):
    word,sign,date = arm
    j, result, trace = 0,[],[]
    for i,x in enumerate(row):
        trace.append(j)
        y = (x + (-sign if decrypt else sign)*ALPHABET.index(word[j]))%83
        result.append(y)
        j = (j+1+(x if decrypt else y)+int(date[i%8]))%len(word)
    return result,trace


def replay(plain,wire,trace,arm):
    word,sign,date = arm
    n = len(wire)
    ds = list(map(int,date*(1+n//8)))
    idx = [(i+s+sum(ds[:i]))%len(word) for i,s in enumerate(accumulate(wire,initial=0)) if i<n]
    assert idx==trace
    key = [ord(word[j])-65 for j in idx]
    assert [(x+sign*k)%83 for x,k in zip(plain,key)]==wire
    assert translate(plain,arm,False)==(wire,trace)


def controls():
    samples = {}
    for lang,start in [('english_pg5186','In primeval times'),('finnish_pg7000','Mieleni minun')]:
        text = Path('data/reference_texts/kalevala_'+lang+'.txt').read_text()
        verse = unicodedata.normalize('NFC',text[text.index(start):])[:5000].upper()
        letters = ''.join(x for x in verse if x.isalpha())
        samples[lang] = letters
    stats = []
    for arm in MENU:
        for decrypt in (False,True):
            row = list(range(83))
            y,tr = translate(row,arm,decrypt)
            p,c = (y,row) if decrypt else (row,y)
            assert translate(c,arm,True)==(p,tr)
            replay(p,c,tr,arm)
        for lang,text in samples.items():
            starts = []
            for n in LENGTHS:
                for off in range(2000):
                    segment = text[off:off+n-1]
                    if not set(segment)<=set(HEAD):
                        continue
                    p = list(map(ALPHABET.index,segment))
                    c,tr = translate(p,arm,False)
                    if legal(c):
                        break
                else:
                    raise ValueError('no legal plant')
                starts.append(off)
                assert len(c)==n-1 and translate(c,arm,True)==(p,tr)
                replay(p,c,tr,arm)
                b = len(p)//2
                bad = c.copy()
                bad[b] = next(v for v in range(83) if v not in c[b-1:b+2])
                q,_ = translate(bad,arm,True)
                assert legal(bad) and q[:b]==p[:b] and q[b]!=p[b] and translate(p,arm,False)[0]!=bad
            stats.append([MENU.index(arm),lang,starts])
    return stats


def evaluate(rows,arm):
    outputs,scores = [],[]
    for row in rows:
        p,tr = translate(row,arm,True)
        replay(p,row,tr,arm)
        s = ''.join(ALPHABET[x] for x in p)
        outputs.append(s)
        scores.append(max(map(len,re.findall('[A-ZÅÄÖa-o ]+',s)),default=0))
        length = best = 0
        for char in s:
            length = length+1 if char.isalpha() or char==' ' else 0
            best = max(length,best)
        assert scores[-1]==best
    return outputs,scores


def shuffle(rows,i):
    rng = random.Random(int.from_bytes(sha256(f'W535|N1|{i}'.encode()).digest(),'big'))
    packet,tries = [],[]
    for row in rows:
        count = 0
        while True:
            x = row.copy()
            rng.shuffle(x)
            count += 1
            if legal(x):
                break
        assert sorted(row)==sorted(x)
        packet.append(x)
        tries.append(count)
    return packet,tries


def main():
    start = time.perf_counter()
    meta = dict(menu=MENU,alphabet=ALPHABET,controls=controls())
    frames,rows = inputs()
    meta['frames'] = frames
    meta['panels'] = NAMES
    actual, matrix = zip(*(evaluate(rows,a) for a in MENU))
    originals = json.loads(Path('data/derived/messages.json').read_text())['messages']
    for arm,plaintext in zip(MENU,actual):
        for frame,s,name in zip(frames,plaintext,NAMES):
            raw = frame+translate(list(map(ALPHABET.index,s)),arm,False)[0]
            assert raw==originals[name]['values']
    meta['runs'] = matrix
    maxima = list(map(max,matrix))
    meta['maxima'] = maxima
    nulls = []
    strongest = -1
    for i in range(1,200):
        packet,tries = shuffle(rows,i)
        out,sc = zip(*(evaluate(packet,a) for a in MENU))
        stats = list(map(max,sc))
        nulls.append([i,tries,stats])
        if max(stats)>strongest:
            strongest = max(stats)
            winner = stats.index(strongest)
            selected = out[winner]
            meta['nullWinner'] = [i,winner,strongest]
    meta['nulls'] = nulls
    meta['tailNumerator'] = 1+sum(max(x[-1])>=max(maxima) for x in nulls)
    meta['seconds'] = time.perf_counter()-start
    (OUT/'screen.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1)+'\n')
    (OUT/'read.txt').write_text('\n'.join(f'{i}\n'+'\n'.join('|' + row + '|' for row in block) for i,block in enumerate([*actual,selected]))+'\n')
    print(maxima,meta['tailNumerator'],meta['nullWinner'],meta['seconds'])


if __name__=='__main__':
    main()

"""Independent comparison using complete cycles and residuals."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

from deadline import MENU, OUT, NAMES, ALPHABET, translate, LENGTHS, legal


def packet():
    by_name = {name:{} for name in NAMES}
    for r in csv.DictReader(open('data/derived/trigrams.csv')):
        by_name[r['message']][int(r['index'])] = int(r['digits_base5'], 5)
    return [[d[i] for i in range(2,len(d))] for d in by_name.values()]


def generate(label,i):
    h = hashlib.sha256(f'W535|{label}|{i}'.encode()).hexdigest()
    return random.Random(int(h,16))


def decode(row,arm):
    word,sign,digits = arm
    turns = [int(x) for x in digits]
    pre = [sum(turns[:i]) for i in range(8)]
    indices = []
    ranks = []
    total = 0
    for t,c in enumerate(row):
        q,r = divmod(t,8)
        j = (total + q*(8+sum(turns)) + r + pre[r]) % len(word)
        indices.append(j)
        ranks.append((c-sign*(ord(word[j])-65)) % 83)
        total += c
    return ranks,indices


def longest(row,head=False):
    boundary = -1
    best = 0
    for i,x in enumerate(row):
        if x>=30 and (head or x<68):
            best = max(best,i-boundary-1)
            boundary = i
    return max(best,len(row)-boundary-1)


def scores(rows):
    runs,heads = [],[]
    for arm in MENU:
        values = [decode(x,arm)[0] for x in rows]
        runs.append(max(map(longest,values)))
        heads.append(max(longest(v,True) for v in values))
    return runs,heads


def surrogate(rows,k,i):
    rng = generate('N'+str(k),i)
    result = []
    counts = []
    for row in rows:
        n = 0
        while True:
            n += 1
            rest = list(row[k-1:])
            rng.shuffle(rest)
            x = [66]+row[:k-1]+rest
            if not any(x[j]==x[j-1] for j in range(1,len(x))):
                assert Counter(x)==Counter([66]+row)
                result.append(x[1:])
                counts.append(n)
                break
    return result,counts


def sample(lang):
    if lang=='EN':
        name,start,end = 'english_pg5186','In primeval times','RUNE II.'
    else:
        name,start,end = 'finnish_pg7000','Mieleni minun','Toinen runo'
    raw = Path('data/reference_texts/kalevala_'+name+'.txt').read_text()
    s = unicodedata.normalize('NFC',raw[raw.index(start):raw.index(end,raw.index(start))]).upper()
    return ''.join(c for c in s if c.isalpha())


def positive():
    records = []
    for lang in ('EN','FI'):
        source = sample(lang)
        for a,arm in enumerate(MENU):
            for i in range(1,7):
                rng = generate(f'K-{a}-{lang}',i)
                packet,starts = [],[]
                for length in LENGTHS:
                    for _ in range(10000):
                        pos = rng.randrange(len(source)-length+2)
                        if pos in starts:
                            continue
                        text = source[pos:pos+length-1]
                        if not set(text)<=set(ALPHABET[:29]):
                            continue
                        known = [ALPHABET.index(c) for c in text]
                        wire,trace = translate(known,arm,False)
                        if legal(wire):
                            assert decode(wire,arm)==(known,trace)
                            packet.append(wire)
                            starts.append(pos)
                            break
                    else:
                        raise ValueError('sample cap')
                runs,heads = scores(packet)
                assert runs[a]==heads[a]==135
                records.append([lang,a,i,starts,runs,heads])
    return records


def main():
    start = time.perf_counter()
    meta = json.loads((OUT/'screen.json').read_text())
    reading = (OUT/'read.txt').read_text().splitlines()
    reading = [s[1:-1] if i%10 else s for i,s in enumerate(reading)]
    rows = packet()
    result = {}
    actual,head = scores(rows)
    assert actual==meta['maxima']
    result['head'] = head
    changes = []
    for a,arm in enumerate(MENU):
        idx = diff = flips = 0
        for b,row in enumerate(rows):
            plain,path = decode(row,arm)
            assert ''.join(ALPHABET[x] for x in plain)==reading[a*10+b+1]
            assert longest(plain)==meta['runs'][a][b]
            other,positions = decode(row,MENU[a-a%3])
            idx += sum(x!=y for x,y in zip(path,positions))
            diff += sum(x!=y for x,y in zip(plain,other))
            flips += sum((30<=x<68)!=(30<=y<68) for x,y in zip(plain,other))
        changes.append([idx,diff,flips])
    result['changes'] = changes
    print(head,changes)
    for k in (1,24):
        draws = []
        best = -1
        for i in range(1,200):
            p,counts = surrogate(rows,k,i)
            runs,heads = scores(p)
            if k==1:
                assert meta['nulls'][i-1]==[i,counts,runs]
            draws.append([max(runs),max(heads)])
            if max(runs)>best:
                best = max(runs)
                a = runs.index(best)
                winner = [i,a,best]
                text = [''.join(ALPHABET[v] for v in decode(row,MENU[a])[0]) for row in p]
        if k==1:
            assert text==reading[121:] and winner==meta['nullWinner']
        else:
            (OUT/'conditional.txt').write_text('\n'.join(text)+'\n')
        tails = [1+sum(d[j]>=x for d in draws) for j,x in enumerate([max(actual),max(head)])]
        result[str(k)] = dict(draws=draws,winner=winner,tails=tails)
        print(k,winner,tails)
    result['positive'] = positive()
    for lang in ('EN','FI'):
        for d in range(3):
            s = [(a,r) for l,a,i,o,r,h in result['positive'] if l==lang and a%3==d]
            print(lang,d,len(s),sum(r.count(135)==1 for a,r in s),
                  sum(all(x<135 for j,x in enumerate(r) if j%3!=d) for a,r in s))
    result['seconds'] = time.perf_counter()-start
    print(result['seconds'])
    (OUT/'contrast.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()

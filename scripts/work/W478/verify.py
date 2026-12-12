"""Independent W478 arithmetic, counter and N replay. Alternate null fixes equality structure."""
import hashlib
import itertools
import json
import random
import string
import sys
import time
from pathlib import Path
from collections import Counter

sys.path.insert(0, 'scripts/work/W004')
from replay import read_trigram_digits

ROOT = Path('results/work/W478')
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
A = string.ascii_uppercase + 'ÅÄÖ ' + ''.join(sorted(string.punctuation[:-4]+string.digits)) + 'abcdefghijklmno'
KEY = dict(B='BLOOD',W='WHISKEY',S='SILVER')
ARMS = [''.join(p)+op for p in itertools.permutations('BWS') for op in 'FRI']


def convert(values, tag, reverse):
    out = []
    for i in range(0,len(values),3):
        part = values[i:i+3]
        if reverse:
            part = [A.index(ch) + ord(KEY[tag[j]][(i//3)%len(KEY[tag[j]])])-65
                    for j,ch in enumerate(part)]
        if len(part) == 3:
            a,b,c = part
            if tag[3] == 'F':
                part = [2*a+b+c,a+b,a+b+c] if reverse else [a-c,b-a+c,c-b]
            elif tag[3] == 'R':
                part = [a+c,a+b+c,b+c] if reverse else [b-c,b-a,a-b+c]
        elif len(part) == 2 and tag[3] != 'I':
            part[1] += part[0] if reverse else -part[0]
        if reverse:
            out.extend(x%83 for x in part)
        else:
            for j,x in enumerate(part):
                word = KEY[tag[j]]
                out.append(A[(x-A.index(word[(i//3)%len(word)]))%83])
    return out if reverse else ''.join(out)


def count(texts):
    best = [0,NAMES[0],0]
    upper = total = 0
    for name,text in zip(NAMES,texts):
        run = 0
        for pos,c in enumerate(text):
            if c.isalpha() or c == ' ':
                upper += not c.islower()
                total += 1
                run += 1
                if run > best[0]:
                    best = [run,name,pos+1-run]
            else:
                run = 0
    return best+[upper,total]


def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(
        ('W478|%s|%d'%(arm,i)).encode('ascii')).digest(),'big'))


def randomize(pkt,arm,i,marker):
    if i == 0:
        return pkt
    g = rng(arm,i)
    if arm == 'chart':
        perm = list(range(83))
        perm.remove(marker)
        g.shuffle(perm)
        perm.insert(marker,marker)
        assert sorted(perm)==list(range(83)) and perm[marker]==marker
        return [[perm[x] for x in row] for row in pkt]
    new = []
    for source in pkt:
        while True:
            row = list(source)
            g.shuffle(row)
            if not any(x==y for x,y in zip([marker]+row,row)):
                new.append(row)
                break
    return new


def main():
    start = time.perf_counter()
    assert count(['123']) == [0,'east1',0,0,0]
    assert count(['ab#cd','XY']) == [2,'east1',0,2,6]
    assert count(['abcdefghijklmno']) == [15,'east1',0,0,15]
    scores = json.loads((ROOT/'scores.json').read_text())
    read = json.loads((ROOT/'read.json').read_text())
    summary = json.loads((ROOT/'summary.json').read_text())
    assert A == summary['alphabet'] and len(A)==83
    d = read_trigram_digits(Path('data/derived/trigrams.csv'))
    chart = sorted({x for name in NAMES for x in d[name][1:]})
    pkt = [[chart.index(x) for x in d[name][2:]] for name in NAMES]
    assert list(map(len,pkt)) == summary['payload_lengths']
    assert all(d[name][1]==66 for name in NAMES)
    outcomes = []
    for arm,seq in [('N',range(100)),('chart',range(1,1000))]:
        largest = -1
        series = []
        for i in seq:
            p = randomize(pkt,arm,i,chart.index(66))
            top = -1
            for tag in ARMS:
                text = [convert(row,tag,False) for row in p]
                for name,s,row in zip(NAMES,text,p):
                    rebuilt = [d[name][0],66]+[chart[x] for x in convert(s,tag,True)]
                    assert rebuilt == (d[name] if not i else d[name][:2]+[chart[x] for x in row])
                entry = count(text)
                if arm == 'N':
                    assert scores[i]['scores'][tag] == entry
                    if not i:
                        assert read[tag] == text
                if entry[0] > top:
                    top = entry[0]
                    chosen = tag
                if i and entry[0] > largest:
                    largest = entry[0]
                    best = [i,tag,entry,text]
            if arm == 'N':
                assert scores[i]['winner']==chosen and scores[i]['maximum']==top
            if i:
                series.append(top)
            else:
                target = top
                assert top==summary['actual_max'] and chosen==summary['actual_winner']
        tail = (1+sum(x>=target for x in series))/(1+len(series))
        if arm == 'N':
            assert best[:2]==summary['null_winner'] and tail==summary['tail']
            assert read['null%d_%s'%tuple(best[:2])] == best[3]
        outcomes.append(dict(arm=arm,distribution=sorted(Counter(series).items()),
                             best=best,tail=tail))
        print(arm, best[:3],tail,flush=True)
    (ROOT/'verify.json').write_text(json.dumps(
        dict(outcomes=outcomes,seconds=time.perf_counter()-start),indent=1,ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()

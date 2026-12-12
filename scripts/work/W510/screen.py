"""W510. Run from repository root with python3 -B."""
import hashlib
import itertools
import json
import math
import random
import re
import statistics
import os
import time
import unicodedata
from collections import Counter
from pathlib import Path

OUT = Path('results/work/W510')
REG = Path('results/work/W424/registration.json')
TREE = json.loads(REG.read_text())
L = TREE['body_lengths']
D = {(a,b):d for a,b,d in TREE['pair_depths']}
assert L == [98,102,117,101,136,123,118,119,113] and len(D) == 36
LANG = dict(EN='english_pg5186', FI='finnish_pg7000')
ARMS = ['scaled','fixed','uniform']


def save(name, value):
    (OUT/(name+'.json')).write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n')


def rng_for(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W510|{arm}|{i}'.encode()).digest(),'big'))


def book(lang):
    path = Path('data/reference_texts/kalevala_'+LANG[lang]+'.txt')
    parts = re.split(r'(?m)^(?:RUNE [IVXL]+\.| +\w+ runo) *$', path.read_text('utf-8-sig'))[1:]
    assert len(parts) == 50
    if lang == 'EN':
        parts[-1] = parts[-1].split('\nEPILOGUE')[0]
        parts = [s.strip().split('\n',1)[1].replace('BOOK II','') for s in parts]
    else:
        parts[-1] = parts[-1].split('*** END OF')[0]
    texts = [''.join(c for c in unicodedata.normalize('NFC', s.upper()) if c.isalpha()) for s in parts]
    return texts, path


def source(lang):
    texts,path = book(lang)
    freq = Counter(''.join(texts[:16]))
    return texts[16:], freq, hashlib.sha256(path.read_bytes()).hexdigest()


def generate(rng, texts):
    text = rng.choice(texts)
    words = []
    for a,n in enumerate(L):
        d = max((D[b,a] for b in range(a)), default=0)
        prefix = next((words[b][:d] for b in range(a) if D[b,a] == d),'')
        for _ in range(10000):
            start = rng.randrange(len(text)-n+1)
            word = prefix + text[start+d:start+n]
            if all(word[D[b,a]] != other[D[b,a]] for b,other in enumerate(words)):
                break
        else:
            raise RuntimeError('source cap')
        words.append(word)
    assert all(len(os.path.commonprefix([words[a], words[b]])) == d
               for (a,b),d in D.items())
    return words


def allocate(word, freq, arm, divisor=3):
    counts = Counter(word)
    doubles = {a for a,b in zip(word,word[1:]) if a == b}
    sizes = {c:min(5,math.ceil(n/divisor)) for c,n in counts.items()}
    while sum(sizes.values()) > 83:
        donor = min(sizes, key=lambda c:(-sizes[c],c))
        assert sizes[donor] > 1
        sizes[donor] -= 1
    base = sum(sizes.values())
    if arm == 'fixed':
        q,r = divmod(base,len(sizes))
        sizes = {c:q+int(i<r) for i,c in enumerate(sorted(counts,key=lambda x:(-freq[x],x)))}
    moves = 0
    for c in sorted(doubles):
        if sizes[c] == 1:
            if sum(sizes.values()) == 83:
                donors = [a for a in sizes if sizes[a] > 1+(a in doubles)]
                donor = min(donors,key=lambda a:(-sizes[a],a))
                sizes[donor] -= 1
                moves += 1
            sizes[c] += 1
    return sizes, base, moves


def replay_allocation(word, freq, arm, divisor=3):
    letters = sorted(set(word))
    minima = [1+int(c+c in word) for c in letters]
    sizes = [len(range(0,min(word.count(c),5*divisor),divisor)) for c in letters]
    total = min(83,sum(sizes))
    if arm == 'fixed':
        sizes = [0]*len(letters)
        for i in itertools.islice(itertools.cycle(sorted(range(len(letters)),key=lambda j:-freq[letters[j]])),total):
            sizes[i] += 1
    else:
        while sum(sizes)>83:
            sizes[sizes.index(max(sizes))] -= 1
    sizes = list(map(max,sizes,minima))
    moves = max(0,sum(sizes)-83)
    for _ in range(moves):
        possible = [s if s>m else 0 for s,m in zip(sizes,minima)]
        assert max(possible)
        sizes[possible.index(max(possible))] -= 1
    return dict(zip(letters,sizes)),total,moves


def emit(rng, word, sizes):
    pool = {}
    start = 0
    for c,s in sorted(sizes.items()):
        pool[c] = range(start,start+s)
        start += s
    previous = -1
    wire = []
    for c in word:
        options = pool[c] if sizes else range(83)
        x = options[rng.randrange(len(options)-int(previous in options))]
        if previous in options and x >= previous:
            x += 1
        assert x in options and x != previous
        wire.append(x)
        previous = x
    perm = list(range(83))
    rng.shuffle(perm)
    i,j = wire[0],perm.index(66)
    perm[i],perm[j] = perm[j],perm[i]
    out = bytes(perm[x] for x in wire)
    assert out[0] == 66 and all(a!=b for a,b in zip(out,out[1:]))
    if sizes:
        seen = {}
        for c,x in zip(word,out):
            assert seen.setdefault(x,c)==c
        assert all(n<=sizes[c] for c,n in Counter(seen.values()).items())
    return out


def occupancy(row):
    counts = Counter(row)
    result = len(counts),list(counts.values()).count(1)
    sizes = [len(list(g)) for _,g in itertools.groupby(sorted(row))]
    assert result == (len(sizes),sizes.count(1))
    return result


def features(pairs):
    x = [9*n-sum(L) for n in L]
    means = [sum(y)/9 for y in zip(*pairs)]
    slopes = [sum(a*b for a,b in zip(x,y))/sum(a*b for a,b in zip(x,L)) for y in zip(*pairs)]
    return means+slopes


def simulate(lang, arm, texts, freq, size=512, tag='', divisor=3):
    digest = hashlib.sha256()
    rows = []
    audit = Counter()
    for i in range(10000):
        rng = rng_for(f'{lang}-{tag}{arm}',i)
        words = generate(rng,texts) if arm!='uniform' else [' '*n for n in L]
        wires = []
        for word in words:
            sizes = {}
            if arm!='uniform':
                sizes,base,moves = allocate(word,freq,arm,divisor)
                assert (sizes,base,moves) == replay_allocation(word,freq,arm,divisor)
                audit.update(panels=1, base=base, spare=sum(sizes.values())-base, transfers=moves)
            wires.append(emit(rng,word,sizes))
        packet = b''.join(wires)
        digest.update(packet)
        pairs = list(map(occupancy,wires))
        if len(set(packet)) == 83:
            rows.append(pairs)
            if len(rows) == size:
                return rows,dict(proposals=i+1, sha256=digest.hexdigest(), audit=audit)
    raise RuntimeError('proposal cap')


def mean(rows):
    return list(map(statistics.mean,zip(*rows)))


def distance(x,c,sd):
    return math.sqrt(sum(((a-b)/s)**2 for a,b,s in zip(x,c,sd) if s))


def classify(samples):
    training = [rows[:256] for rows in samples]
    centers = list(map(mean,training))
    sd = list(map(statistics.stdev,zip(*sum(training,[]))))
    matrix = [[0]*3 for _ in ARMS]
    tails = []
    for a,rows in enumerate(samples):
        own = []
        for x in rows[256:]:
            ds = [distance(x,c,sd) for c in centers]
            matrix[a][ds.index(min(ds))] += 1
            own.append(ds[a])
        tails.append(sorted(own))
    passed = all(row[i]>=205 and (i==0 or row[0]<=12) for i,row in enumerate(matrix))
    return dict(sd=sd, centers=centers, confusion=matrix, qualified=passed,
                q95=[t[243] for t in tails]),tails


def main():
    start = time.perf_counter()
    report = {}
    for lang in LANG:
        texts,freq,pin = source(lang)
        samples, audits = zip(*(simulate(lang,a,texts,freq) for a in ARMS))
        stats,tails = classify([list(map(features,s)) for s in samples])
        print(lang,stats, audits,flush=True)
        report[lang] = dict(stats=stats, audit=audits, source=pin, training=freq,
                            lengths=list(map(len,texts)), alphabet=sorted(set(''.join(texts))))
        (OUT/(lang+'.json')).write_text(json.dumps(samples,separators=(',',':'))+'\n')
    report['seconds'] = time.perf_counter()-start
    save('calibration',report)


if __name__ == '__main__':
    main()

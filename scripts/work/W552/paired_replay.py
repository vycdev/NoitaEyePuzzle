"""Reproduce the two proposal streams from W510's alternate parser and counts."""
import hashlib
import json
import random
import time
from collections import Counter
from test_screen import OUT, model, evaluate
from replay import read_book, plan, lengths, fork


def seed(lang,part,i):
    b = f'W534|{lang}-20261203552-W552-pair-{part}|{i}'.encode()
    return random.Random(int(hashlib.sha256(b).hexdigest(),16))


def shuffle(r,names):
    for j in range(len(names)-1,0,-1):
        k = r.randint(0,j)
        names[j],names[k] = names[k],names[j]


def source(r,verses):
    text = r.choice(verses)
    words = []
    for n,row in zip(lengths,fork):
        d = max(row)
        prefix = words[row.index(d)][:d] if d else ''
        for _ in range(10000):
            start = r.randint(0,len(text)-n)
            w = prefix+text[start+d:start+n]
            if all(w[:k]==v[:k] and w[k]!=v[k] for k,v in zip(row,words)):
                words.append(w)
                break
        else:
            raise RuntimeError('source cap')
    return words


def independent(r,words,banks):
    result = []
    for w,b in zip(words,banks):
        start = {}
        x = 0
        for letter in sorted(b):
            start[letter] = x
            x += b[letter]
        symbols = [-1]
        for c in w:
            symbols.append(r.choice([v for v in range(start[c],start[c]+b[c]) if v!=symbols[-1]]))
        perm = list(range(83))
        shuffle(r,perm)
        leader = perm[symbols[1]]
        def remap(v):
            return 66 if v==leader else leader if v==66 else v
        result.append(bytes(remap(perm[x]) for x in symbols[1:]))
    return result


def shared(r,words,banks):
    result = []
    digits = []
    for i,w in enumerate(words):
        d = max(fork[i])
        j = fork[i].index(d)
        out = list(result[j][:d]) if d else []
        ranks = digits[j][:d] if d else []
        used = set(out+[66])
        free = sorted(set(range(83))-used)
        shuffle(r,free)
        names = {(w[k],ranks[k]):out[k] for k in range(d)}
        for k in range(d,len(w)):
            x = w[k]
            m = min(banks[h][x] for h in range(i,len(words)) if h==i or fork[h][i]>k)
            options = [v for v in range(m) if not k or w[k-1]!=x or ranks[-1]!=v]
            v = r.choice(options)
            ranks.append(v)
            if (x,v) not in names:
                names[x,v] = free.pop() if k else 66
            out.append(names[x,v])
        result.append(bytes(out))
        digits.append(ranks)
    return result


def audit(lang,ref):
    texts,freq = read_book(lang)
    m = model(lang)
    def call(wires):
        rows = []
        for y in wires:
            h = Counter(min(5,y.count(v)) for v in set(y))
            rows.append([h[k] for k in range(1,6)])
        return evaluate(m,lang,rows)[1]
    h = hashlib.sha256()
    cross = [[0,0],[0,0]]
    for i in range(ref['attempts']):
        words = source(seed(lang,'source',i),texts[14:])
        banks = [plan(w,freq,False) for w in words]
        a = independent(seed(lang,'independent',i),words,banks)
        b = shared(seed(lang,'coupled',i),words,banks)
        u,v = b''.join(a),b''.join(b)
        h.update(u)
        h.update(v)
        if all(x in u and x in v for x in range(83)) and all(
                b[j][:d]==b[k][:d] and b[j][d]!=b[k][d]
                for j,row in enumerate(fork) for k,d in enumerate(row[:j])):
            cross[call(a)][call(b)] += 1
    assert cross==ref['cross'] and h.hexdigest()==ref['sha256']
    print(lang,cross,flush=True)
    return dict(cross=cross,sha256=h.hexdigest())


def main():
    before = time.perf_counter()
    ref = json.loads((OUT/'paired.json').read_text())
    out = {lang:audit(lang,ref[lang]) for lang in ('EN','FI')}
    out['seconds'] = time.perf_counter()-before
    (OUT/'paired_replay.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()

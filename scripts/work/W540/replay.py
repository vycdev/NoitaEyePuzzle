"""Physical and canonical replay, separate placement relaxation."""
import hashlib
import json
import random
import time
import unicodedata
from collections import Counter
from pathlib import Path
from .screen import OUT, K


def physical():
    data = json.loads(Path('data/derived/messages.json').read_text())['messages']
    bodies, cuts = {}, {}
    for i in range(1,6):
        for prefix in ('east','west'):
            name = prefix+str(i)
            if name not in data:
                continue
            d = data[name]
            values, cuts[name] = [], []
            for u,v in zip(d['rows'][::2], d['rows'][1::2]):
                cuts[name].append(max(0,len(values)-1))
                for k in range(0,len(u),3):
                    a,b = u[k:k+3], v[k:k+3]
                    values.append(int(f'{a[0]}{a[1]}{b[0]}',5))
                    if len(a)==3:
                        values.append(int(f'{b[2]}{b[1]}{a[2]}',5))
            assert values == d['values']
            bodies[name] = values[1:]
    return bodies,cuts


def source():
    lines = unicodedata.normalize('NFC',K.read_text()).splitlines()
    out = []
    for lo,hi in [(5394,5860),(5860,6516)]:
        stream = ''.join(c.upper() for l in lines[lo:hi-1] for c in l if c.isalpha())
        for phrase in ('UKKO POHJOLAN SOKEA','UNTAMOLAN UMPISILMÄ'):
            p = phrase.replace(' ','')
            for j in range(len(stream)):
                if stream.startswith(p,j):
                    out.append(phrase)
    assert out == [lines[n-1].strip().rstrip(',').upper() for n in (5792,6438)]
    return out


def tokens(text, side, cuts=(), m=3):
    word, seq, crossings = '', [], []
    chunks = ['']
    n = 0
    for c in text+' ':
        if c.isalpha() and n in cuts:
            chunks.append('')
        n += int(c.isalpha())
        chunks[-1] += c
    for chunk in chunks:
        if word:
            crossings.append((len(seq)+len(word),len(word)))
        for c in chunk:
            if c.isalpha():
                word += c
            elif word:
                w = word if side=='L' else word[::-1]
                block = [c+str(i%m) for i,c in enumerate(w)]
                seq.extend(block if side=='L' else block[::-1])
                word = ''
    return seq, crossings


def pattern(s):
    first = {}
    return [first.setdefault(v,i) for i,v in enumerate(s)]


def witness(s,w):
    for j,(u,v) in enumerate(zip(pattern(s),pattern(w))):
        if u!=v:
            i = min(u,v)
            return [i,j,w[i],w[j]]
    return None


def replay():
    d = json.loads((OUT/'screen.json').read_text())
    bodies,cuts = physical()
    starts = {n: sorted(cs+[1]) for n,cs in cuts.items()}
    assert starts == d['starts']
    lines = source()
    table = {(r,k): tokens(' '.join(lines[::1-2*r]),k)[0] for r in [0,1] for k in 'LR'}
    for i,a,j,x,repl,bad in d['checks']:
        s = table[i%4//2,'LR'[i%2]]
        y = x.copy()
        y[a+j] = repl
        for z,expected in [(x,None),(y,bad)]:
            assert z[0]==66 and all(u!=v for u,v in zip(z,z[1:]))
            assert witness(s,z[a:a+35]) == expected
    check, cross = [],Counter()
    for name,x in bodies.items():
        for a in starts[name]:
            if len(x)-a < 35:
                continue
            for (r,k),s in table.items():
                t,c = tokens(' '.join(lines[::1-2*r]),k,[b-a for b in cuts[name] if b>a])
                assert s==t
                cross[r,k] += len(c)
                check.append([name,a,r,k,witness(s,x[a:a+35])])
    assert check==d['records']
    expected = {(r,k):pattern(s) for (r,k),s in table.items()}
    trials = 0
    for i in range(999):
        r = random.Random(int(hashlib.sha256(('W540|N1|%d'%i).encode()).hexdigest(),16))
        counts = [0,0]
        for name,x in bodies.items():
            while True:
                trials += 1
                w = list(x[1:])
                r.shuffle(w)
                w.insert(0,66)
                if not any(w[j-1]==w[j] for j in range(1,len(w))):
                    break
            for a in starts[name]:
                p = pattern(w[a:a+35])
                for rev in [0,1]:
                    counts[rev] += int(p in (expected[rev,'L'],expected[rev,'R']))
        assert counts==d['null'][i]
    return dict(crossings={str(k):v for k,v in cross.items()},records=len(check),shuffle_attempts=trials)


def windows(bodies,l):
    for name,x in bodies.items():
        for a in range(len(x)-l+1):
            for direction in (1,-1):
                yield (name,a,direction),x[a:a+l][::direction]


def relation(s,w):
    a = len(set(zip(s,w)))
    f,b = a==len(set(s)),a==len(set(w))
    assert (f and b)==(pattern(s)==pattern(w))
    return f and b,f,b


def direct(s,w):
    f,b = True,True
    for j in range(len(s)):
        for i in range(j):
            if s[i]==s[j] and w[i]!=w[j]:
                f=False
            if s[i]!=s[j] and w[i]==w[j]:
                b=False
    return f and b,f,b


def separate():
    lines = source()
    bodies,_ = physical()
    # Synthetic cross-line mismatch, both local partitions stay valid.
    s,t = [tokens(l,'L')[0] for l in lines]
    x,y = pattern(s+t)[:len(s)],pattern(s+t)[len(s):]
    j = next(j for j,z in enumerate(t) if z in s)
    z = [82 if c==y[j] else c for c in y]
    assert relation(s+t,x+y)[0] and relation(t,z)[0] and not relation(s+t,x+z)[0]
    assert all(v!=w for a in (x,y,z) for v,w in zip([66]+a,a))
    result = {}
    for mode in range(3):
        pool = []
        for l in lines:
            entries = []
            for k in 'LR':
                s = tokens(l,k)[0]
                for pos,w in windows(bodies,len(s)):
                    rec = relation(s,w)
                    if mode==0:
                        assert rec==direct(s,w)
                    if rec[mode]:
                        entries.append((pos,k,s,w))
            pool.append(entries)
        total, good, locations = Counter(),Counter(),set()
        for (n,a,d),k,s,x in pool[0]:
            for (o,b,e),h,t,y in pool[1]:
                if n==o and a<b+len(t) and b<a+len(s):
                    continue
                total[k+h]+=1
                # Only cross-line constraints remain.
                p,q = (s,x) if mode!=2 else (x,s)
                v,w = (t,y) if mode!=2 else (y,t)
                m = dict(zip(p,q))
                ok = all(m.get(c,u)==u for c,u in zip(v,w))
                if mode==0:
                    ok = ok and relation(s+t,x+y)[0]
                assert ok==relation(s+t,x+y)[mode]
                if ok:
                    good[k+h]+=1
                    locations.add((n,a,d,o,b,e))
        result[('exact','forward','backward')[mode]] = dict(
            local=[Counter(row[1] for row in entries) for entries in pool],
            disjoint=total,joint=good,distinct=len(locations))
    return result


if __name__=='__main__':
    start = time.perf_counter()
    res = replay()
    print(res,flush=True)
    res['separate'] = separate()
    print(res['separate'],time.perf_counter()-start)
    (OUT/'replay.json').write_text(json.dumps(res)+'\n')

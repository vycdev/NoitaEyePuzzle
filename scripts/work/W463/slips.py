"""Enumerate the complete image of low-change window restrictions on a row basis."""
from replay import *
from operator import xor
from functools import reduce
from math import prod
from time import process_time

def patterns(n,rule):
    # Derivative length n, underlying window width n+1.
    if rule=='slip':
        return [0]+[1<<i for i in range(n)]
    return sorted({0}|{(3<<i)>>1 & ((1<<n)-1) for i in range(n+1)})


def build():
    words = []
    for w in ws:
        a,b = w['bodies']
        s,t = w['starts']
        words.append([(1<<glyph[a,s+j])^(1<<glyph[b,t+j]) for j in range(w['width'])])
    return words


def extend(table,rows,start):
    tmp = table.copy()
    kept = []
    for i,r in enumerate(rows):
        v = 1<<(start+len(kept))
        while r:
            k = r.bit_length()-1
            if k not in tmp:
                tmp[k] = r,v
                kept.append(i)
                break
            u,x = tmp[k]
            r ^= u
            v ^= x
    return tmp,kept


def select(words):
    table = {}
    selected = []
    D = [[a^b for a,b in zip(w,w[1:])] for w in words]
    while True:
        candidates = [extend(table,d,len(table)) for d in D]
        j = max(range(len(D)),key=lambda i:len(candidates[i][1]))
        table,rows = candidates[j]
        if not rows:
            break
        selected.append((j,rows))
    return table,selected


def domains(words,selected,rule):
    start = 0
    for j,rows in selected:
        patterns_j = patterns(len(words[j])-1,rule)
        yield sorted({sum(((x>>r)&1)<<(start+k) for k,r in enumerate(rows)) for x in patterns_j})
        start+=len(rows)


if __name__=='__main__':
    words = build()
    table,selected = select(words)
    print(len(table),[(j+1,len(rows)) for j,rows in selected])
    for rule in ('slip','error'):
        print(rule,prod(map(len,domains(words,selected,rule))))


def bits(v):
    while v:
        yield (v&-v).bit_length()-1
        v &= v-1


def columns(words,table):
    # For each independent derivative bit, return a complete colouring
    # (free label bits zero) with that bit alone active.
    expressions = {}
    for i in sorted(table):
        r,v = table[i]
        for j in bits(r^(1<<i)):
            v ^= expressions.get(j,0)
        expressions[i] = v
    cols = []
    for h in range(len(table)):
        color = sum(1<<j for j,v in expressions.items() if v>>h&1)
        packed = [sum((bin(color&r).count('1')%2)<<i for i,r in enumerate(word)) for word in words]
        cols.append([color]+[(v^(v>>1))&((1<<(len(word)-1))-1) for v,word in zip(packed,words)])
    return cols


def expand(part,cols):
    for settings in product(*part):
        mask = sum(settings)
        vector = [0]*len(cols[0])
        for h in bits(mask):
            vector = list(map(xor,vector,cols[h]))
        yield vector


def enumerate_basis(words,rule):
    start = process_time()
    table,selected = select(words)
    cols = columns(words,table)
    banks = list(domains(words,selected,rule))
    cut = 0
    while prod(map(len,banks[cut:]))>10000:
        cut+=1
    right = list(expand(banks[cut:],cols))
    lookups = []
    for j,w in enumerate(words,1):
        lookup = defaultdict(int)
        for h,v in enumerate(right):
            lookup[v[j]] |= 1<<h
        lookups.append((j,patterns(len(w)-1,rule),lookup,{}))
    lookups.sort(key=lambda t:len(t[1])/len(t[2]))
    values = []
    for v in expand(banks[:cut],cols):
        assert process_time()-start<600
        allowed = (1<<len(right))-1
        for j,p,lookup,cache in lookups:
            a = v[j]
            if a not in cache:
                cache[a] = sum(lookup.get(a^y,0) for y in p)
            allowed &= cache[a]
            if not allowed:
                break
        for h in bits(allowed):
            values.append(v[0]^right[h][0])
    assert len(set(values))==len(values)
    return dict(rank=len(table),basis=[(j+1,rows) for j,rows in selected],
                candidates=prod(map(len,banks)),right=len(right)),values


def summarize(words,values,rule):
    incident = {x for w in words for r in w for x in bits(r)}
    assert len(incident)==78
    full = sum(1<<x for x in incident)
    hist = Counter()
    reps = set()
    for v in values:
        for w in words:
            seq = [bin(r&v).count('1')%2 for r in w]
            cost = sum(a!=b for a,b in zip(seq,seq[1:])) if rule=='slip' else min(seq.count(0),seq.count(1))
            assert cost<=1
        reps.add(min(v,v^full))
        hist[min(bin(v).count('1'),bin(v^full).count('1'))]+=1
    assert len(reps)==len(values)
    return dict(orbits=len(reps),minority=hist,balanced=sum(n for x,n in hist.items() if x>=36))


def tiny():
    rng = Random(46307)
    for case in range(24):
        words = [[(1<<rng.randrange(8))^(1<<rng.randrange(8)) for i in range(rng.randrange(2,8))]
                 for j in range(rng.randrange(2,7))]
        for rule in ('slip','error'):
            report,values = enumerate_basis(words,rule)
            def signature(v):
                seqs = [[bin(r&v).count('1')%2 for r in w] for w in words]
                if rule=='slip' and any(sum(a!=b for a,b in zip(s,s[1:]))>1 for s in seqs):
                    return None
                if rule=='error' and any(min(s.count(0),s.count(1))>1 for s in seqs):
                    return None
                return tuple(tuple(x^s[0] for x in s) for s in seqs)
            assert {signature(v) for v in range(256)}-{None}==set(map(signature,values))


if __name__=='__main__':
    tiny()
    report = {}
    for rule in ('slip','error'):
        r,values = enumerate_basis(words,rule)
        r.update(summarize(words,values,rule))
        print(rule,r['orbits'],r['balanced'],r['minority'])
        report[rule] = r
    (out/'slips.json').write_text(json.dumps(report,indent=1)+'\n')

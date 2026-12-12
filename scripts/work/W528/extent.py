"""Enumerate every possible prehistory/split/endpoint and all common widths."""
from collections import Counter
import math
import time
from statistics import median
from replay import rebuild, generate
from margins import metrics
from screen import holm, save


def direct(s,cut):
    trie = {}
    node = trie
    old = set()
    begin = 0
    any_hit = whole_hit = 0
    for i,c in enumerate(s):
        if c in node:
            node = node[c]
            if i>=cut and id(node) in old:
                any_hit = any_hit or len(s)-i
                if begin>=cut:
                    whole_hit = len(s)-i
                    break
        else:
            node[c] = {}
            if i<cut and node is not trie:
                old.add(id(node[c]))
            node = trie
            begin = i+1
    return any_hit,whole_hit


def intervals(s):
    # For each old edge traversed, every split between creation and use
    # qualifies, and so does every endpoint beyond the reuse.
    created = {}
    events = []
    pos = 0
    for i in range(len(s)):
        word = s[pos:i+1]
        if word not in created:
            created[word] = i+1
            pos = i+1
        elif len(word)>=2:
            events.append((created[word],pos,i))
    return events


def history(left,right=b''):
    s = left+right
    totals = [0,0,0]
    witnesses = []
    for start in range(len(left)):
        seq = s[start:]
        events = intervals(seq)
        for k in ([len(left)-start] if right else range(1,len(seq))):
            a,b = direct(seq,k)
            x = max((len(seq)-i for birth,pos,i in events if birth<=k<=i),default=0)
            y = max((len(seq)-i for birth,pos,i in events if birth<=k<=pos),default=0)
            assert (a,b)==(x,y)
            totals[0] += len(seq)-k
            totals[1] += x
            totals[2] += y
            if x and len(witnesses)<2:
                witnesses.append([start,k+start,len(s)-x+1,x,y])
    return dict(counts=totals,examples=witnesses)


def tails(bank,t):
    # Kronecker substitution, no coefficient exceeds the number of draws.
    n = math.prod(map(len,bank))
    shift = n.bit_length()
    lower = sum(min(v) for v in bank)
    packed = math.prod(sum(1<<((x-min(v))*shift) for x in v) for v in bank)
    dist = {0:1}
    for v in bank:
        nxt = Counter()
        for x,m in Counter(v).items():
            for y,r in dist.items():
                nxt[x+y] += m*r
        dist = nxt
    assert sum(dist.values())==n
    assert sum(m<<((x-lower)*shift) for x,m in dist.items())==packed
    return [sum(m for x,m in dist.items() if sign*x<=sign*t)/n for sign in [1,-1]]


def widths(rows):
    results = []
    for w in range(1,min(map(len,rows))//2+1):
        bank = [[metrics(s[k-w:k],s[k:k+w])[0] for k in range(w,len(s)-w+1)] for s in rows]
        join = [metrics(a[-w:],b[:w])[0] for a,b in zip(rows,rows[1:])]
        raw = tails(bank[:-1],sum(join))+tails(bank[1:],sum(join))
        wins = sum(x<median(v) for x,v in zip(join,bank))
        results.append(dict(width=w,joins=join,p=raw,wins=wins))
    adj = holm([p for r in results for p in r['p']])
    for i,r in enumerate(results):
        r['holm'] = adj[4*i:4*i+4]
    return results


def describe(rows):
    return dict(interiors=[history(s) for s in rows],
                breaks=[history(a,b) for a,b in zip(rows,rows[1:])])


if __name__=='__main__':
    t = time.perf_counter()
    rows = rebuild()
    out = dict(eye=describe(rows),widths=widths(rows),motif=describe(generate('continuous',1)))
    for key in ['eye','motif']:
        for k,v in out[key].items():
            print(key,k,list(map(sum,zip(*(r['counts'] for r in v)))),[r['counts'][1] for r in v])
    print('wins',[(r['width'],r['wins']) for r in out['widths'] if r['wins']>=6])
    for j in range(4):
        print(min((r['p'][j],r['width'],r['holm'][j]) for r in out['widths']))
    save('extent',out,t)

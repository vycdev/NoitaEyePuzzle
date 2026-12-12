"""Variable-gap framing and exact upper bounds for partial quotations."""
from collections import Counter
import json
import math
import time
from bounds import source, physical, OUT


def paths(words, y, limit=1):
    tail = [sum(map(len,words[i:])) for i in range(len(words))]
    def extend(i, start, seen):
        if start+tail[i]>len(y):
            return 0
        updated = seen.copy()
        for g,c in zip(y[start:],words[i]):
            if updated.setdefault(g,c)!=c:
                return 0
        if i+1==len(words):
            return 1
        return sum(extend(i+1,start+len(words[i])+gap,updated) for gap in range(limit+1))
    return [extend(0,j,{}) for j in range(len(y)-tail[0]+1)]


def masks(words, y, limit=1):
    # Work from the opposite end. Each candidate word has a bit per site
    # and a mask of other sites forbidden by its glyphs for each letter.
    table = []
    for word in words:
        row = {}
        for j in range(len(y)-len(word)+1):
            glyphs = y[j:j+len(word)]
            if any(glyphs[b]==glyphs[a] and word[b]!=word[a]
                   for b in range(len(word)) for a in range(b)):
                continue
            present = sum(1<<g for g in set(glyphs))
            allowed = {c:sum(1<<g for g in set(glyphs[t] for t,v in enumerate(word) if v==c))
                       for c in set(word)}
            row[j] = (present,allowed)
        table.append(row)
    hist = [0]*(len(y)-sum(map(len,words))+1)
    def visit(i,j,used,allowed):
        if j not in table[i]:
            return
        present,local = table[i][j]
        if any((v & used) & ~allowed.get(c,0) for c,v in local.items()):
            return
        if i==0:
            hist[j]+=1
            return
        a = allowed.copy()
        for c,v in local.items():
            a[c] = a.get(c,0)|v
        for gap in range(limit+1):
            visit(i-1,j-len(words[i-1])-gap,used|present,a)
    for j in table[-1]:
        visit(len(words)-1,j,0,{})
    return hist


def menu(words,y,limit=1):
    slack = len(y)-sum(map(len,words))
    ways = Counter({0:1})
    for _ in words[1:]:
        nxt = Counter()
        for k,v in ways.items():
            for d in range(limit+1):
                nxt[k+d]+=v
        ways = nxt
    return sum(v*max(0,slack-k+1) for k,v in ways.items())


def fragments(s,cut,y):
    # For each possible split and start, extend as far as the map permits.
    hist = Counter()
    examples = []
    for b in range(1,len(y)):
        for l in range(1,min(cut,b)+1):
            m = {}
            bound = set(y[b-l:b])
            n = 0
            for t in range(-l,min(len(s)-cut,len(y)-b)):
                if m.setdefault(y[b+t],s[cut+t])!=s[cut+t]:
                    break
                if t>=0:
                    n+=y[b+t] in bound
                    hist[l+t+1,n]+=1
                    examples.append((n,l+t+1,b,l))
    return hist,max(examples)


def pairwise(s,cut,y):
    # Advance right endpoint. Every unequal-letter pair on an equal glyph
    # excludes starts through the earlier site of that pair, inclusively.
    hist = Counter()
    for b in range(1,len(y)):
        start = max(0,b-cut)
        earliest = start
        ties = []
        for j in range(start,min(len(y),b+len(s)-cut)):
            left = -1
            for i in range(start,j):
                if y[i]!=y[j]:
                    continue
                if s[cut+i-b]!=s[cut+j-b]:
                    earliest = max(earliest,i+1)
                if i<b:
                    left = i
            if earliest>=b:
                break
            if j>=b:
                ties.append(left)
                for i in range(earliest,b):
                    hist[j-i+1,sum(t>=i for t in ties)]+=1
    return hist


def main():
    start = time.monotonic()
    words,s = source()
    k = words.index('SECRETS')+1
    cut = sum(map(len,words[:k]))
    checks = 0
    for part in (words,words[:k],words[k:]):
        y = []
        for i,w in enumerate(part):
            if i%2:
                y.append(42)
            y.extend(ord(c)-65 for c in w)
        assert paths(part,y)==masks(part,y) and paths(part,y)[0]>0
        y[0] = y[1]
        assert paths(part,y)==masks(part,y) and paths(part,y)[0]==0
        checks+=2
    plant = list(map(ord,s))
    h,ex = fragments(s,cut,plant)
    assert h==pairwise(s,cut,plant) and ex[:2]==(39,79)
    data = {}
    total = Counter()
    panels,_ = physical()
    for key,p in panels.items():
        for direction,y in [('forward',p),('backward',p[::-1])]:
            result = {}
            for name,part in [('all',words),('left',words[:k]),('right',words[k:])]:
                counts = paths(part,y)
                assert counts==masks(part,y)
                result[name] = [menu(part,y),sum(counts)]
            hist,ex = fragments(s,cut,y)
            assert hist==pairwise(s,cut,y)
            total.update(hist)
            result.update(longest=max(hist)[0],best=ex,passing=sum(v for (l,n),v in hist.items() if n>=8))
            data[key+' '+direction] = result
    for name in ('all','left','right'):
        print(name,[sum(d[name][i] for d in data.values()) for i in range(2)])
    print(max(total),sum(total.values()),max((v['best'],k) for k,v in data.items()))
    print('seconds',time.monotonic()-start)
    (OUT/'framing.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,
        plants=checks+1,data=data,histogram=[[l,n,v] for (l,n),v in sorted(total.items())]),indent=2)+'\n')

if __name__=='__main__':
    main()

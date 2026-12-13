"""Independent CSV route, literal pattern replay and rank capacity certificate."""
import csv, json, itertools, random, hashlib, time
from pathlib import Path
from collections import Counter
out = Path('results/work/W601')
panels = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
signs = {'A':['BRING THE TREASURE HERE','SEEK THE END'],
         'B':['TELEPORT','CONVERGE THE EDGES'],
         'C':['YOUR REWARD','NOT A MIMIC'],'R':['REFRESHIMG']}


def read():
    raw = {}
    with open('data/derived/trigrams.csv') as f:
        rows = csv.reader(f)
        next(rows)
        for k,i,_,_,digits,v in rows:
            panel = k[0].upper()+k[-1]
            x = raw.setdefault(panel,[])
            assert len(x)==int(i) and int(digits,5)==int(v)
            x.append(int(v))
    chart = sorted({v for x in raw.values() for v in x[1:]})
    xs = [[chart.index(v) for v in raw[p][1:]] for p in panels]
    assert len(chart)==83 and all(x[0]==66 and ok(x) for x in xs)
    return xs


def ok(x):
    return not any(x[j]==x[j-1] for j in range(1,len(x)))


def generator(arm,num):
    s = 'W601|%s|%d'%(arm,num)
    return random.Random(int(hashlib.sha256(s.encode('ascii')).hexdigest(),16))


def shuffled(xs,num):
    r = generator('N',num)
    ys = []
    for x in xs:
        y = x[1:]
        while True:
            r.shuffle(y)
            if y[0]!=66 and ok(y):
                ys.append([66]+y)
                break
    return ys


def phrases(num):
    r = generator('text',num)
    new = {}
    result = {}
    for k in 'ABCR':
        result[k]=[]
        for s in signs[k]:
            for w in s.split():
                if w not in new:
                    a = list(w)
                    if num:
                        r.shuffle(a)
                    new[w]=''.join(a)
            result[k].append(''.join(new[w] for w in s.split()))
    return result


def flag(text):
    return ''.join(''.join(c if i%2==0 else c.lower() for i in range(len(list(g))))
                   for c,g in itertools.groupby(text))


def pattern(key,d):
    p,bits = key.split('-')
    slots = dict(zip('ABCR',map(int,bits[:3]+'0')))
    t,spans = '',[]
    for k in p:
        if t and bits[-1]=='1':
            t+='#'
        u = d[k][slots[k]]
        spans.append([len(t),len(t)+len(u)])
        t+=u
    return flag(t),spans


def conflict(t,x):
    seen,inv = {},{}
    for j,(a,b) in enumerate(zip(t,x)):
        l = seen.setdefault(a,j)
        r = inv.setdefault(b,j)
        if l!=r:
            i = min(l,r)
            return [i,j,t[i]+a,x[i],b]


def match(t,x):
    return len(set(zip(t,x)))==len(set(t))==len(set(x))


def audit(xs,row):
    key = row['id']
    t,spans = pattern(key,phrases(0))
    assert row['text']==t and row['spans']==spans
    cut = spans[-1][0]
    assert row['bound']==[j for j in range(cut,len(t)) if t[j] in set(t[:cut])]
    total,local,best,cross,hits,train = 0,0,None,[],[],[]
    for p,x in zip(panels,xs):
        for i in range(1,len(x)-len(t)+1):
            total+=1
            y = x[i:i+len(t)]
            why = conflict(t,y)
            if not why:
                hits.append([p,i])
            elif best is None or why[1]>best[0]:
                best = [why[1],[p,i],why]
            if not why or why[1]>=cut:
                train.append([p,i])
            if all(match(t[a:b],y[a:b]) for a,b in spans):
                local+=1
                if why:
                    cross.append([[p,i],why])
    for k in ('hits','train','best','cross','local'):
        assert row[k]==locals()[k]
    assert row['starts']==total


def deficit(t,x):
    need = Counter(t)
    have = Counter(x[1:])
    for h in range(max(need.values()),0,-1):
        a,b = [sum(v>=h for v in m.values()) for m in (need,have)]
        if a>b:
            return [h,a,b]


def feasible(t,x):
    return all(a<=b for a,b in zip(sorted(Counter(t).values(),reverse=True),
                    sorted(Counter(x[1:]).values(),reverse=True)+[0]*len(t)))


def construct(t,x,emit=False):
    # The chosen token/rank names exist only inside this check.
    bag = Counter(x[1:])
    for flip in range(len(set(t))):
        letters = sorted(Counter(t),key=lambda c:-t.count(c))
        a = letters.index(t[0])
        letters[a],letters[flip] = letters[flip],letters[a]
        assign = dict(zip(letters,sorted(bag,key=lambda k:(-bag[k],k))))
        y = [66]+[assign[c] for c in t]
        if y[1]==66 or Counter(y[1:])-bag:
            continue
        left = bag-Counter(y[1:])
        while left:
            allowed = [v for v in left if v!=y[-1]]
            if not allowed:
                break
            v = max(allowed,key=left.get)
            y.append(v)
            left.subtract([v])
            left = +left
        if not left:
            assert Counter(x)==Counter(y) and ok(y) and match(t,y[1:1+len(t)])
            return tuple(y) if emit else True
    return False


def support(xs,t):
    result = []
    for x in xs:
        bad = deficit(t,x)
        assert bool(bad)!=feasible(t,x)
        result.append(bad or ('yes' if construct(t,x) else 'unknown'))
    return result


def replay_draw(xs,d,keys):
    total = [0]*4
    for key in keys:
        t,spans = pattern(key,d)
        m = spans[-1][0]
        j = 2*int(len(spans)==4)
        # Find the most frequent training token. Only consider placements
        # where its first and last occurrences share a rank.
        c = Counter(t[:m]).most_common(1)[0][0]
        a,b = t.index(c),t.rindex(c,0,m)
        for x in xs:
            for i in range(1,len(x)-len(t)+1):
                if x[i+a]==x[i+b] and not conflict(t[:m],x[i:i+m]):
                    total[j]+=1
                    total[j+1]+=int(not conflict(t,x[i:i+len(t)]))
    return total


if __name__=='__main__':
    start = time.monotonic()
    xs = read()
    data = json.loads((out/'primary.json').read_text())['rows']
    keys = [row['id'] for row in data]
    for row in data+json.loads((out/'orders.json').read_text()):
        audit(xs,row)
    tables = {}
    for row in data:
        t = row['text']
        tables[row['id']] = [support(xs,t[:row['spans'][-1][0]]),support(xs,t)]
    standalone = {}
    for texts in phrases(0).values():
        for s in texts:
            t = flag(s)
            h = [[p,i] for p,x in zip(panels,xs) for i in range(1,len(x)-len(t)+1)
                 if match(t,x[i:i+len(t)])]
            standalone[t] = [support(xs,t),h]
            print(t,len(h),standalone[t][0],flush=True)
    (out/'support.json').write_text(json.dumps(dict(menu=tables,single=standalone)))
    for k in ('ABC','ARBC'):
        for j in range(2):
            print(k,j,Counter(str(w) for a,b in tables.items() if a.startswith(k+'-') for w in b[j]),flush=True)
    draws = json.loads((out/'controls.json').read_text())
    assert len(draws)==999
    for i,counts in enumerate(draws,1):
        assert replay_draw(shuffled(xs,i),phrases(0),keys)+replay_draw(xs,phrases(i),keys)==counts
    print('replay',time.monotonic()-start)

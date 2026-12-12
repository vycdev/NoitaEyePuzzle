"""Find depth-two reuse from actual pair occurrences and parse boundaries."""
from collections import defaultdict
import json
import time
from extent import describe
from replay import rebuild, lengths
from screen import OUT, rng, save, holm, reg


def count(a,b=b''):
    s = a+b
    positions = defaultdict(list)
    for i in range(len(s)-1):
        positions[s[i:i+2]].append(i)
    candidates = []
    eligible = set()
    for pair,indices in positions.items():
        for j in indices:
            for i in indices:
                if i+2>j or (b and not (i+2<=len(a)<=j)):
                    continue
                prev = [k for k in range(i) if s[k]==s[i]]
                candidates.append([list(pair),i,j,prev])
                if prev:
                    eligible.add((i,j))
    # For each possible origin, only depth-two edges with projected reuse matter.
    by_event = defaultdict(list)
    n = 0
    for start in range(max((s.rfind(s[i:i+1],0,i) for i,j in eligible),default=-1)+1):
        table = set()
        births = {}
        first_end = {}
        i = start
        while i<len(s):
            k = i+1
            while k<=len(s) and s[i:k] in table:
                if k==i+2:
                    old = births[s[i:k]]
                    if (old,i) in eligible:
                        by_event[old,i].append(start)
                        for split in ([len(a)] if b else range(old+2,i+1)):
                            first_end.setdefault(split,k)
                k += 1
            if k<=len(s):
                table.add(s[i:k])
                if k==i+2:
                    births[s[i:k]] = i
            i = k
        n += sum(len(s)-k+1 for k in first_end.values())
    return dict(n=n,candidates=candidates,events=[[i,j,x] for (i,j),x in by_event.items()])


def packet(rows,audit=False):
    own = [count(a) for a in rows]
    cross = [count(a,b) for a,b in zip(rows,rows[1:])]
    if audit:
        direct = describe(rows)
        for group,key in [(own,'interiors'),(cross,'breaks')]:
            assert [v['n'] for v in group]==[v['counts'][2] for v in direct[key]]
    return own,cross


def summary(groups):
    return [sum(r['n'] for r in g) for g in groups]+[sum(bool(r['n']) for r in g) for g in groups]+[
        sum(len(r['candidates']) for r in g) for g in groups]


def run():
    t = time.perf_counter()
    rows = rebuild()
    data = json.loads(open('data/derived/messages.json').read())['messages']
    abc = sorted(set(x for m in data.values() for x in m['values'][1:]))
    heads = [abc.index(data[name]['values'][24]) for name in reg['panel_order']]
    obs = packet(rows,True)
    base = summary(obs)
    print(base,obs)
    null = []
    for case in range(999):
        g = rng('N',case)
        new = []
        for h,row in zip(heads,rows):
            while True:
                seq = list(row)
                g.shuffle(seq)
                if h!=seq[0] and all(x!=y for x,y in zip(seq,seq[1:])):
                    break
            new.append(bytes(seq))
        null.append(summary(packet(new,case<3)))
    ni = sum((n-24)*(n-25)*(n-23)//6 for n in lengths)
    nb = sum((a-24)*(b-24) for a,b in zip(lengths,lengths[1:]))
    def stats(r):
        return [-r[0],r[1],r[1]*ni-r[0]*nb]
    p = [(1+sum(stats(r)[j]>=x for r in null))/1000 for j,x in enumerate(stats(base))]
    print(p,holm(p),[sum(col)/999 for col in zip(*null)])
    save('sparse',dict(eye=obs,summary=base,null=null,p=p,holm=holm(p)),t)


if __name__=='__main__':
    run()

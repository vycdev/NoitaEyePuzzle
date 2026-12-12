"""Exact sparse pattern projection for four distinct free intervals."""
from screen import *
from itertools import product


def blocks(x):
    d = defaultdict(list)
    for k,v in enumerate(x):
        d[v].append(k)
    return [g for g in d.values() if len(g)>=2]


def choose(groups,left,selected=()):
    if not left:
        yield tuple(sorted(selected))
        return
    for j,g in enumerate(groups):
        for size in range(2,min(len(g),left+1)+1):
            for part in combinations(g,size):
                yield from choose(groups[j+1:],left-size+1,selected+part)


def repeats(x):
    later = [j for j,v in enumerate(x) if v in x[:j]]
    for part in combinations(later,5):
        starts = {}
        for j in part:
            starts.setdefault(x[j], [k for k in range(j) if x[k]==x[j]])
        for early in product(*starts.values()):
            yield tuple(sorted(early+part))


def projected(x,method):
    table = {}
    count = 0
    for part in method(x):
        key = code(x[i] for i in part)
        val = (part[-1]-part[0]+1,part)
        if key not in table or val<table[key]:
            table[key]=val
        count+=1
    return table,count


def by_class(x):
    return choose(blocks(x),5)


def embeddings(x,key):
    # Assign all appearances of each repeated role, then check their order.
    need = blocks(key)
    avail = blocks(x)
    def visit(k,used,loc):
        if k==len(need):
            yield tuple(loc)
            return
        slots = need[k]
        for j,g in enumerate(avail):
            if j in used:
                continue
            for sub in combinations(g,len(slots)):
                trial = loc.copy()
                for a,b in zip(slots,sub):
                    trial[a]=b
                known = [v for v in trial if v>=0]
                if known==sorted(known):
                    yield from visit(k+1,used|{j},trial)
    return visit(0,set(),[-1]*len(key))


def interruptions(x,w,limit):
    found = {}
    for d in range(limit+1):
        for s in range(len(x)-w-d+1):
            y = x[s:s+w+d]
            if len(y)-len(set(y))<5:
                continue
            for holes in combinations(range(1,len(y)-1),d):
                part = tuple(s+k for k in range(len(y)) if k not in holes)
                key = code(x[k] for k in part)
                if w-1-max(key)>=5:
                    found.setdefault(key,(d,part))
    return found


def verify_deletions(x,w,limit):
    out = {}
    for s in range(len(x)-w+1):
        for end in range(s+w,min(s+w+limit,len(x))+1):
            sub = x[s:end]
            if len(sub)-len(set(sub))<5:
                continue
            pool = {sub}
            for _ in range(end-s-w):
                pool = {z[:j]+z[j+1:] for z in pool for j in range(1,len(z)-1)}
            for z in pool:
                if w-len(set(z))>=5:
                    key = bytes(sorted(set(z),key=z.index).index(v) for v in z)
                    out[key]=min(out.get(key,limit+1),len(sub)-w)
    return out


def checks():
    x = bytes(range(13))+bytes(range(5))
    key = code(x)
    for i in range(4):
        y = x[:i+2]+bytes(range(30,30+i))+x[i+2:]
        a = interruptions(y,18,3)
        assert a[key][0]==i
        assert {k:v[0] for k,v in a.items()}==verify_deletions(y,18,3)
        assert not interruptions(y[:-1]+bytes([77]),18,3)
        assert projected(y,by_class)==projected(y,repeats)
        assert len(projected(y,by_class)[0])==1
    for x in (b'ababacacb',b'abcabcabcabc',b'aaaaaaaab',b'aaaaaabbbbcccc'):
        assert projected(x,by_class)==projected(x,repeats)


def main():
    start = time.perf_counter()
    checks()
    rows,_,masks = inputs()
    pieces = [(i,a,row[a:b]) for i,(row,m) in enumerate(zip(rows,masks[1]))
               for a,b in free_intervals(len(row),m) if b-a-len(set(row[a:b]))>=5]
    assert set(i for i,_,_ in pieces)=={0,3,4,5,6}
    inventory = []
    panels = defaultdict(dict)
    for i,a,x in pieces:
        table,n = projected(x,by_class)
        if i in (0,6):
            assert (table,n)==projected(x,repeats)
        for key,(width,part) in table.items():
            val = (width,tuple(a+j for j in part))
            panels[key][i]=min(panels[key].get(i,val),val)
        inventory.append((PANELS[i],a,len(x),n,len(table)))
        print(inventory[-1],flush=True)
    hist = Counter(len(t) for t in panels.values())
    four = []
    anchors = [key for key,d in panels.items() if {0,6}&set(d)]
    for key in anchors:
        replay = {}
        for i,a,x in pieces:
            for part in embeddings(x,key):
                assert bij(key,bytes(x[j] for j in part))
                val = (part[-1]-part[0]+1,tuple(a+j for j in part))
                replay[i]=min(replay.get(i,val),val)
        assert replay==panels[key]
        if len(replay)>=4:
            four.append((sorted(v[0] for v in replay.values())[3],list(key),replay))
    assert len(four)==sum(v for k,v in hist.items() if k>=4)
    print(hist,len(anchors),sorted(four)[:2],flush=True)
    res = dict(inventory=inventory,hist=hist,four=sorted(four),anchors=len(anchors),tests={})
    for w in W:
        if not four or min(four)[0]>w+3:
            res['tests'][w]='excluded by span bound'
            continue
        hits = defaultdict(dict)
        for i,a,x in pieces:
            if len(x)<w:
                continue
            table = interruptions(x,w,3)
            assert {k:v[0] for k,v in table.items()}==verify_deletions(x,w,3)
            for k,(d,part) in table.items():
                hits[k][i]=min(hits[k].get(i,4),d)
        res['tests'][w]=[max((sum(v<=d for v in g.values()) for g in hits.values()),default=0)
                         for d in range(4)]
    res['seconds']=time.perf_counter()-start
    (OUT/'gaps.json').write_text(json.dumps(res,indent=1)+'\n')
    print(res['tests'],res['seconds'])


if __name__=='__main__':
    main()

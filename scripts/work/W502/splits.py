"""All 6/3 partitions, fixed BPE and dictionary-independent bounds."""
from run import *
from itertools import combinations

TEST=list(combinations(range(9),3))
ORDERS=[tuple(j for j in range(9) if j not in t)+t for t in TEST]

def dictionary(rows,runs,check=False):
    edges=defaultdict(list)
    for j,(row,rs) in enumerate(zip(rows,runs)):
        for a,b in rs:
            for i in range(a,b-1):
                edges[row[i:i+2]].append((j,i,b))
    # No extension can acquire a new supporting panel.
    stack=list(edges.items())
    shared={}
    while stack:
        word,loc=stack.pop()
        if len(set(j for j,i,b in loc))<4: continue
        shared[word]=[(j,i) for j,i,b in loc]
        extensions=defaultdict(list)
        for j,i,b in loc:
            if i+len(word)<b:
                extensions[rows[j][i:i+len(word)+1]].append((j,i,b))
        stack.extend(extensions.items())
    if check:
        other=defaultdict(list)
        for j,rs in enumerate(runs):
            for a,b in rs:
                for i in range(a,b):
                    for k in range(i+2,b+1):
                        other[rows[j][i:k]].append((j,i))
        assert {k:v for k,v in other.items() if len(set(j for j,i in v))>=4}==shared
    return edges,shared

def blocks(rows,runs):
    return [b'\xfd'.join(row[a:b] for a,b in rs) for row,rs in zip(rows,runs)]

def allsplits(rows,runs=RUNS,check=False):
    v=blocks(rows,runs)
    packets=[b'\xfe'.join(v[i] for i in order)+b'\xff' for order in ORDERS]
    lines=score(packets)
    edges,shared=dictionary(rows,runs,check)
    if not check:
        return [max(l[0] for l in lines),max(l[2] for l in lines),len(shared)]
    data=[]
    for t,p,l in zip(TEST,packets,lines):
        assert l==replay(p)
        hold=set(t)
        upper=sum(sum(j in hold for j,i,b in occ) for occ in edges.values()
                  if len({j for j,i,b in occ}-hold)>=2)
        eligible=sum(len({j for j,i in occ}&hold)>=2 and len({j for j,i in occ}-hold)>=2
                     for occ in shared.values())
        assert l[0]<=upper and l[2]<=eligible
        data.append([t,*l[:3],upper,eligible])
    return dict(splits=data,shared=[[list(w),loc] for w,loc in shared.items()],
                edges=[[list(w),[(j,i) for j,i,b in loc]] for w,loc in edges.items()
                       if len(set(j for j,i,b in loc))>=2],
                support=sorted(Counter(len({j for j,i,b in occ}) for occ in edges.values()).items()),
                maxes=[max(x[k] for x in data) for k in range(1,6)])

def main():
    start=time.monotonic()
    _,rows=load()
    result={}
    for name,runs in [('main',RUNS),('suffix',[[(24,n)] for n in LENS]),('full',[[(0,n)] for n in LENS])]:
        rec=allsplits(rows,runs,True)
        result[name]=rec
        print(name,rec['support'],rec['maxes'],len(rec['shared']),rec['splits'][-1],flush=True)
    rec=result['main']
    obs=[rec['maxes'][0],rec['maxes'][2],len(rec['shared'])]
    p=[]
    for arm,fn in [('N',shuffle),('R',rename)]:
        hist=Counter()
        for i in range(999):
            q=fn(rows,rng('eye-'+arm,i))
            hist[tuple(allsplits(q))]+=1
        result[arm]=sorted(hist.items())
        p.extend((1+sum(n for v,n in hist.items() if v[j]>=obs[j]))/1000 for j in range(3))
    result.update(p=p,holm=holm(p),seconds=time.monotonic()-start)
    save('splits.json',result)
    print(p,holm(p),result['seconds'])

if __name__=='__main__': main()

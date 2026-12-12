"""Re-enumerate negative disjoint cases independently, with a subset DP."""
from prepare import D,O,books,eyes,lens,names,steps,witness
import json
from audit import rows
import bisect

def enumerate_starts(book,wire,t,m,ids,required=0):
    # Compile a list of source equality edges, ordered by left endpoint.
    sets=[[] for _ in wire]
    longest=max(map(len,wire))
    for r,x in enumerate(book):
        q=0
        last={}
        edges=[]
        for j,c in enumerate(x):
            tag=(q%m,c,ids[r][j] if ids else 0)
            # An edge at distance >= longest cannot occur in any window.
            if tag in last and j-last[tag]<longest:edges.append((last[tag],j))
            last[tag]=j
            q+=steps(c,t)
        edges.sort()
        edges.append((len(x),len(x)+136))
        for b,y in enumerate(wire):
            k=0
            n=len(y)
            for s in range(len(x)-n+1):
                while edges[k][0]<s:k+=1
                u=k
                repeated=0
                while edges[u][0]<s+n:
                    i,j=edges[u]
                    if j<s+n:
                        repeated+=1
                        if y[i-s]!=y[j-s]:break
                    u+=1
                else:
                    if repeated<required:continue
                    cuts=[0]+([j for j in range(1,n) if ids[r][s+j]!=ids[r][s+j-1]] if ids else [])+[n]
                    if all(witness(x[s+i:s+j],y[i:j],t,m)[0]==j-i for i,j in zip(cuts,cuts[1:])):
                        sets[b].append((r+1,s))
    return sets

def fail(sets):
    # The earliest finish for a subset dominates every later finish.
    tab={0:(0,0)}
    for mask in sorted(range(1,512),key=lambda a:bin(a).count('1')):
        ends=[]
        for b,spans in enumerate(sets):
            if mask>>b&1 and mask^(1<<b) in tab:
                i=bisect.bisect_left(spans,tab[mask^(1<<b)])
                if i<len(spans):
                    r,s=spans[i]
                    ends.append((r,s+lens[b]))
        if ends:tab[mask]=min(ends)
    assert 511 not in tab
    minimal=[u for u in range(1,512) if u not in tab and all((u^(1<<b)) in tab for b in range(9) if u>>b&1)]
    return dict(feasible_subsets=len(tab),minimal_obstructions=[[names[b] for b in range(9) if u>>b&1] for u in minimal],
                coordinates={name:v for name,v in zip(names,sets) if len(v)<=20})

if __name__=='__main__':
    book=dict(books())
    _,wire=eyes()
    with (D/'lines').open() as f:
        ids={lang:[list(map(int,f.readline().split())) for _ in range(50)] for lang in book}
    results={}
    for file,key in [('period','covered'),('line-joint','coverage')]:
        for row in rows(file):
            if row[key]!='9' or row['disjoint']=='1':continue
            lang,t,m=row['lang'],row['t'],row['m']
            sets=enumerate_starts(book[lang],wire,t,int(m),ids[lang] if file=='line-joint' else None)
            if file=='period':
                counts=[int(row[f'hits{b}']) for b in range(9)]
            else:
                counts=[int(r['hits']) for r in rows('line') if (r['lang'],r['t'],r['m'])==(lang,t,m)]
            assert list(map(len,sets))==counts
            res=fail(sets)
            print(file,lang,t,m,res['feasible_subsets'],res['minimal_obstructions'][:3])
            results[f'{file}:{lang}:{t}:{m}']=res
    for row in rows('predict'):
        if row['disjoint']=='1' or int(row['score'])<1:continue
        lang,t,m=row['lang'],row['t'],row['m']
        sets=enumerate_starts(book[lang],wire,t,int(m),None,int(row['score']))
        assert all(sets)
        res=fail(sets)
        print('predict',lang,t,m,res['feasible_subsets'],res['minimal_obstructions'][:3])
        results[f'predict:{lang}:{t}:{m}']=res
    (O/'interval.json').write_text(json.dumps(results,indent=2)+'\n')

"""Independent edit census from CSV and positionwise letter-set intersections."""
import csv,json,time
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product,combinations

output=Path('results/work/W509')
def readings():
    panels=defaultdict(list)
    with open('data/derived/trigrams.csv') as table:
        for row in csv.DictReader(table):
            if int(row['index'])>=2:
                panels[row['message']].append(int(row['value']))
    return list(panels.values())

def equalities(g):
    return tuple((i,j) for i in range(len(g)) for j in range(i+1,len(g)) if g[i]==g[j])

def forms(base):
    out=set()
    for cut in range(len(base)+1):
        for remove in (0,1):
            for token in ['']+list('ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ_'):
                out.add(base[:cut]+token+base[cut+remove:])
    return sorted(out)

def classes(base):
    menu=forms(base)
    by=defaultdict(set)
    cells=defaultdict(set)
    for i,w in enumerate(menu):
        edges=[]
        for c in set(w):
            loc=[j for j,h in enumerate(w) if h==c]
            for off in (0,1): edges.extend(combinations(loc[off::2],2))
        key=len(w),tuple(sorted(edges))
        by[key].add(i)
        for j,c in enumerate(w): cells[j,c].add(i)
    return menu,by,cells

def compatible(b,base,d):
    for x in range(len(b)):
        for n in range(len(base)-1,len(base)+2):
            if x+n>len(b): continue
            g=b[x:x+n]
            ids=d.get((n,equalities(g)))
            if ids: yield x,g,ids

def census(panels,a,t):
    l,lg,lc=classes(a)
    r,rg,rc=classes(t)
    count=Counter()
    for b in panels:
        for (x,u,li),(y,v,ri) in product(compatible(b,a,lg),compatible(b,t,rg)):
            if x+len(u)>y: continue
            count['both_local']+=1
            if sum(h in set(u) for h in v)<4: continue
            count['four']+=1
            links=[(i,j) for j,h in enumerate(v) for i,z in enumerate(u) if h==z]
            # Each edge restricts BOTH candidate pools to their common letter set.
            # Intersect these restrictions sequentially, with one branch per letter.
            stack=[(li,ri)]
            for i,j in links:
                nxt=[]
                for ll,rr in stack:
                    common={l[k][i] for k in ll}&{r[k][j] for k in rr}
                    for c in common: nxt.append((ll&lc[i,c],rr&rc[j,c]))
                stack=nxt
                if not stack: break
            for ll,rr in stack:
                for i,j in product(ll,rr):
                    count['same_letter']+=1
                    text=l[i]+r[j]
                    if any(len({s for s,q in zip(u+v,text) if c==q})>2 for c in set(text)): continue
                    count['phase']+=1
    return count,len(l),len(r)

if __name__=='__main__':
    tic=time.monotonic()
    expected=json.loads((output/'edits.json').read_text())
    b=readings()
    result={}
    for s in ('POHJOLANAKKA','POHJOLANEMÄNTÄ'):
        cnt,n,m=census(b,s,'TUONELANJOUTSEN')
        assert cnt==expected[s]['counts'] and [n,m]==expected[s]['menus']
        result[s]=cnt
    result['seconds']=time.monotonic()-tic
    print(result)
    (output/'replay.json').write_text(json.dumps(result,ensure_ascii=False)+'\n')

"""Independent raw-cycle deletion observer; shares only literal specification."""
from itertools import combinations
from time import process_time
from algebra import specs,LOWER,PILOT_PAIRS

def deleted(p,n,b):
    raw=[(j*b)%p for j in range(p)]
    cycle=[x for x in raw if x<n]
    nxt=[None]*n
    for i,x in enumerate(cycle):nxt[x]=cycle[(i+1)%n]
    return nxt

def canonical(values,n):
    labels=[-1]*n;next_label=0;result=[]
    for value in values:
        if labels[value]<0:
            labels[value]=next_label;next_label+=1
        result.append(labels[value])
    return result

def commutants(table,alphabet,n):
    records=[]
    for shift in range(n):
        failures=[]
        for letter in alphabet:
            for start in range(n):
                left=table[letter][(start+shift)%n]
                right=(table[letter][start]+shift)%n
                if left!=right:failures.append([letter,start])
        records.append([shift,not failures,failures[0] if failures else None])
    return records

def observe(table,n,letter,left,right):
    shift=(right-left)%n;u=left;v=right;advance=None
    for k in range(n):
        if table[letter][v]!=(table[letter][u]+shift)%n and advance is None:advance=k
        u=table[1][u];v=table[1][v]
    count=n+(advance or 0)
    first=[];second=[];u=left;v=right
    for k in range(count):
        u=table[1][u];v=table[1][v];first.append(u);second.append(v)
    first.append(table[letter][u]);second.append(table[letter][v])
    index=first[:n].index(first[-1]) if advance is not None else None
    return dict(pair=[left,right],delta=shift,q=advance,index=index,length=count+1,
                traces=[first,second],partitions=[canonical(first,n),canonical(second,n)],
                transport=advance is None)

def build(pilot=False):
    start=process_time();stored={};cells=[]
    for s in specs(pilot):
        p,n=s['p'],s['n']
        if (p,n) not in stored:
            stored[p,n]={b:deleted(p,n,b) for b in (range(1,p) if p!=101 else LOWER)}
        keys=sorted({b for alphabet in s['menus'] for b in alphabet})
        table={b:stored[p,n][b] for b in keys}
        conflicts=[]
        for a,b in combinations(keys,2):
            for x in range(n):
                if table[a][x]==table[b][x]:conflicts.append([x,a,b])
        central=[commutants(table,a,n) for a in s['menus']]
        cells.append(dict(**s,maps=[[b,table[b]] for b in keys],rotations=central,
                          collisions=conflicts,naming=list(range(n)),rows=[],
                          universal_all_pairs=all(x[1] for x in central[-1])))
    base=process_time()-start;start=process_time()
    for cell in cells:
        pairs=PILOT_PAIRS if pilot else combinations(range(cell['n']),2)
        cell['rows']=[observe(dict(cell['maps']),cell['n'],cell['b'],s,t) for s,t in pairs]
    return dict(version=1,pilot=pilot,capped=False,disagreement=False,cells=cells),dict(base_cpu=base,witness_cpu=process_time()-start)

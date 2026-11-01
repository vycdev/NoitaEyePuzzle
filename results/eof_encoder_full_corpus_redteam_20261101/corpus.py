"""Literal written recipe; source-only generation contains no encoder."""
from itertools import product

def corpus(mini=False):
    rows=[]; pairs=[]
    cells=[(7,2,2 if mini else 5)] if mini else [(7,2,5),(11,3,3)]
    for n,a,limit in cells:
        for length in range(limit+1):
            group=[]
            for w in product(range(a),repeat=length):
                group.append(len(rows)); rows.append(dict(N=n,A=a,name='identity',w=list(w)))
            pairs.extend((x,y) for x in group for y in group)
    if not mini:
        for a in (27,30):
            for name in ('identity','reversal'):
                for kind in ('opening','ending'):
                    if kind=='opening': x=list(range(11))+[a-1]; y=list(range(11))+[a-2]
                    else: x=[a-1,a-2]+list(range(2,10))+[0,1]; y=[a-3,a-4]+list(range(2,10))+[0,1]
                    i=len(rows)
                    rows.extend(dict(N=83,A=a,name=name,w=w) for w in (x,y))
                    pairs.append((i,i+1))
    return rows,pairs

def blocks(x,y):
    for i in range(len(x)+1):
        for j in range(len(y)+1):
            yield i,j,0
            k=1
            while i+k<=len(x) and j+k<=len(y) and x[i+k-1]==y[j+k-1]:
                yield i,j,k; k+=1

def lengths(x,y):
    p=s=0
    while p<min(len(x),len(y)) and x[p]==y[p]: p+=1
    while s<min(len(x),len(y)) and x[len(x)-1-s]==y[len(y)-1-s]: s+=1
    return p,s

def counts(mini=False):
    rows,pairs=corpus(mini); b=l=refs=scan=prefix_labels=boundary_labels=source_block_checks=0
    for u,v in pairs:
        x=rows[u]['w']; y=rows[v]['w']; scan+=8*len(x)
        p,s=lengths(x,y); prefix_labels+=p*(p+1)//2+s*(s+1)//2
        boundary_labels+=len(x)*(len(x)+1)//2
        for i in range(len(x)+1):
            for j in range(len(y)+1):
                for k in range(1,min(len(x)-i,len(y)-j)+1):
                    source_block_checks+=2
                    if x[i+k-1]!=y[j+k-1]: break
        for i,j,k in blocks(x,y): b+=1; l+=k; refs+=int(k>0)
    return dict(rows=2*len(rows),pairs=2*len(pairs),blocks=2*b,block_labels=2*l,
                source_labels=2*sum(len(r['w']) for r in rows),
                deck_entries=2*sum((len(r['w'])+1)*r['N'] for r in rows),
                prefix_scan=2*scan,prefix_labels=2*prefix_labels,
                boundary_labels=2*boundary_labels,source_block_checks=2*source_block_checks,nonempty_blocks=2*refs)

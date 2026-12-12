from base import *
from replay import windows as replay_windows,prev
from itertools import product,chain
from time import perf_counter

def rowdraw(y,head):
    for case in range(1,1000):
        g=rng('Row',case)
        out=[]
        for panel in y:
            while True:
                z=[]
                for a,b in zip([0]+list(range(24,len(panel),26)),range(24,len(panel)+26,26)):
                    part=panel[a:b]
                    g.shuffle(part)
                    z.extend(part)
                assert len(z)==len(panel)
                if legal(z,head):break
            out.append(z)
        yield out

def main():
    start=perf_counter()
    head,y,w=inputs()
    rows=sorted(set((p,j+i,a+sum(widths[:i]),n) for p,j,a,widths,s in w for i,n in enumerate(widths) if i+j==0 or n==26))
    triples=[[rows.index((p,j+i,a+sum(widths[:i]),n)) for i,n in enumerate(widths)]
              for p,j,a,widths,s in w if 'complete' in s]
    settings=list(product(LANG,[1,2],[0,1]))
    grouped=defaultdict(Counter)
    count=defaultdict(Counter)
    check=defaultdict(Counter)
    row_lookup=defaultdict(list)
    for i,(p,j,a,n) in enumerate(rows):
        row_lookup[prev(y[p][a:a+n])].append(i)
    for l,runs in books().items():
        for lines in runs:
            cuts=set(accumulate(map(len,lines),initial=0))
            for rev in [0,1]:
                tape=[w for line in lines for w in line[::1-2*rev]]
                for k in (1,2):
                    x=codes(tape,k)
                    h=settings.index((l,k,rev))
                    for n in [24,26]:
                        for a in range(len(x)-n+1):
                            v=x[a:a+n]
                            packed=a in cuts and a+n in cuts
                            key=canon(v)
                            grouped[key][h]+=1
                            if packed:grouped[key][h+8]+=1
                            count[n,h]['free']+=1
                            count[n,h]['packed']+=packed
                            for i in row_lookup.get(prev(v),()):
                                p,j,b,width=rows[i]
                                assert ties(v)==ties(y[p][b:b+width])
                                check[i][h]+=1
                                if packed:check[i][h+8]+=1
    nulls={}
    for stream,datasets in [('N1',(z for z,_ in draws(y,head))),('Row',rowdraw(y,head))]:
        scores=[Counter(),Counter()]
        for case,z in enumerate(datasets):
            q=[grouped.get(canon(z[p][a:a+n]),{}) for p,j,a,n in rows]
            actual=stream=='N1' and case==0
            if actual:
                assert all(Counter(d)==check[i] for i,d in enumerate(q))
                selected=q
                arms=[]
            for b in [0,1]:
                arm=[]
                for h in range(8*b,8*b+8):
                    good=[i for i in range(len(q)) if h in q[i]]
                    eligible=[j for j,t in enumerate(triples) if all(i in good for i in t)]
                    panels=sorted(set(rows[triples[j][0]][0] for j in eligible))
                    arm.append((len(good),len(eligible),panels))
                maxp=max(len(panels) for _,_,panels in arm[::2])
                if actual:
                    flex=[i for i,d in enumerate(q) if any(h//8==b for h in d)]
                    eligible=[j for j,t in enumerate(triples) if all(i in flex for i in t)]
                    panels=sorted(set(rows[triples[j][0]][0] for j in eligible))
                    arms.append(dict(per_setting=arm,flex=[flex,eligible,panels],maximum=maxp))
                else:scores[b][maxp]+=1
        nulls[stream]=scores
    print(arms,nulls)
    save('local.json',dict(rows=rows,settings=settings,triples=triples,
                           counts={str(k):d for k,d in count.items()},actual=selected,
                           arms=arms,nulls=nulls,seconds=perf_counter()-start))
if __name__=='__main__':main()

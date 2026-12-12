from base import *
from time import perf_counter
from itertools import product

def check(x,y):
    # Independently compare canonical first occurrences, then find the earliest
    # offending predecessor at the first differing ordinal.
    a,b=canon(x),canon(y)
    if a==b:return None
    j=next(j for j in range(len(x)) if a[j]!=b[j])
    return j,next(i for i in range(j) if (a[i]==a[j])!=(b[i]==b[j]))

def controls(pool,head):
    controls=[]
    for l,k,rev in product(LANG,[1,2],[0,1]):
        choices=pool[l,k,rev]
        for kind in range(3):
            g=rng('placement',len(controls)+1)
            eligible=[q for q in choices if (q[0][0]==24,q[0][-1]==26 and q[0][0]==26,q[0][-1]<26)[kind]]
            shape,r,ends,x=g.choice(eligible)
            labels=g.sample([v for v in range(83) if v!=head],len(set(x)))
            y=[labels[i] for i in canon(x)]
            assert legal(y,head) and ties(x)==ties(y) and check(x,y) is None
            j=[shape[0],sum(shape[:2]),len(x)-1][kind]
            bad=y.copy()
            options=list(range(83))
            g.shuffle(options)
            for v in options:
                bad[j]=v
                if legal(bad,head) and ties(bad)!=ties(x):break
            first=min(ties(bad)^ties(x))
            assert first==check(x,bad) and first[0]>=j and legal(bad,head)
            controls.append([l,k,rev,shape,r,ends,j,y[j],bad[j],first])
    return controls

def main():
    start=perf_counter()
    head,y,windows=inputs()
    books_by_lang=books()
    info={'corpus':{},'windows':windows}
    pool=defaultdict(list)
    index=defaultdict(set)
    records=[]
    hits=[]
    path=D/'reject.tsv'
    with path.open('w') as f:
        print('lang k rev runo start cut1 cut2 end panel pair j i equal_token'.replace(' ','\t'),file=f)
        for l,runs in books_by_lang.items():
            info['corpus'][l]=[sum(map(len,runs)),sum(len(line) for run in runs for line in run)]
            for shape in sorted(set(w[3] for w in windows)):
                ws=[w for w in windows if w[3]==shape]
                ids=[i for i,n in enumerate(shape) for _ in range(n)]
                def cross(eq):
                    return {(j,i) for j,i in eq if ids[i]!=ids[j]}
                actual={}
                for p,j,a,_,scopes in ws:
                    z=y[p][a:a+sum(shape)]
                    ey=ties(z)
                    actual[p,j]=z,ey,cross(ey)
                stats=defaultdict(Counter)
                for r,ends,lines in pack(runs,shape):
                    for rev in (0,1):
                        words=[w for line in lines for w in line[::1-2*rev]]
                        for k in (1,2):
                            x=codes(words,k)
                            assert len(x)==sum(shape)
                            ex=ties(x)
                            cx=cross(ex)
                            index[shape,canon(x)].add((l,k,rev))
                            clean=all(j-i>1 for j,i in ex)
                            if clean:pool[l,k,rev].append((shape,r,ends,x))
                            for p,j,a,_,scopes in ws:
                                z,ey,cy=actual[p,j]
                                d=stats[p,j,k,rev]
                                d.update(n=1,clean=int(clean),within=int(ex-cx==ey-cy),
                                         all_rank_ties=int(cy<=cx),all_token_ties=int(cx<=cy),
                                         cross=int(cx==cy),exact=int(ex==ey))
                                first=min(ex^ey,default=None)
                                assert first==check(x,z)
                                row=[l,k,rev,r,*ends,N[p],j]
                                if first:
                                    print(*row,*first,int(first in ex),sep='\t',file=f)
                                    d['prefix']=max(d['prefix'],first[0])
                                else:hits.append(row)
                for (p,j,k,rev),d in stats.items():
                    records.append(dict(lang=l,p=N[p],j=j,k=k,rev=rev,shape=shape,
                                        rank_cross=len(actual[p,j][2]),**d))
    info.update(controls=controls(pool,head),hits=hits,records=records,bulk=receipt(path))
    info['scores']={}
    scores=defaultdict(list)
    attempts=0
    for z,c in draws(y,head):
        attempts+=c
        covered=defaultdict(set)
        for p,j,a,shape,scopes in windows:
            for l,k,rev in index.get((shape,canon(z[p][a:a+sum(shape)])),()):
                for scope in scopes:covered[scope,l,k,rev].add(p)
        for s in SC:
            f,b=[max(len(covered[s,l,k,v]) for l in LANG for k in (1,2)) for v in (0,1)]
            scores[s].append((f,b,f-b))
    for s,rows in scores.items():
        info['scores'][s]=[rows[0],dict(Counter(map(str,rows[1:]))),
                           [sum(r[i]>=rows[0][i] for r in rows)/len(rows) for i in (0,2)]]
        for l,k,v in product(LANG,[1,2],[0,1]):
            t=Counter()
            for row in records:
                if (row['lang'],row['k'],row['rev'])==(l,k,v) and any(
                        N[p]==row['p'] and j==row['j'] and s in scopes for p,j,_,_,scopes in windows):
                    t.update({key:row[key] for key in ['n','clean','within','all_rank_ties','all_token_ties','cross','exact']})
            print(s,l,k,v,*t.values())
    info.update(attempts=attempts,seconds=perf_counter()-start)
    save('main.json',info)
    print(info['scores'],info['corpus'],info['seconds'],info['bulk'])
if __name__=='__main__':main()

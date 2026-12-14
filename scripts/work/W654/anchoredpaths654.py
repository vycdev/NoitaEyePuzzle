"""Close cycles, checking the literal fresh-label equality pattern at every step."""
from collections import Counter
import sys
from common654 import data, cpu, allmoves, solve, save, restore
from audit654 import read
from anchored654 import legs
from filter654 import agree
from continuations import canonical

def complete(p,i,m,n,options,rev,limit=6):
    code,A=legs(p,i,m,rev)
    same,B=legs(p,i,n,rev)
    assert code==same
    original=p['crib'][i][30:]
    prev=p['crib'][i][29]
    counts=Counter()
    for j,g,a,b,fixed in options:
        l,h=sorted((j,g))
        L,R=A(tuple(a)),B(tuple(b))
        inside=list(range(l,h+1))
        outside=[k for k in range(6) if k not in inside]
        idx=inside+outside
        def dfs(step,left,right,u,v):
            if step==6:
                counts['linked']+=1
                w=[left[k] for k in range(6)]
                other=[right[k] for k in range(6)]
                assert other==restore(w[:j]+w[j+1:],g,w[j])
                wa=[L[k][t] for k,t in enumerate(w)]
                sig=canonical(wa+list(code))
                for t in range(20):
                    row=w[:j]+[t]+w[j+1:]
                    r=B(tuple(x==26 for x in row))
                    if sig==canonical([r[k][y] for k,y in enumerate(row)]+list(code)): return
                yield w,other,wa
                return
            k=idx[step]
            for t in sorted(L[k],key=lambda t:(t!=original[k],t)):
                if left.get(k-1,prev if k==0 else None)==t or left.get(k+1)==t: continue
                if k==g and j<g: assert j in left
                if k==j and g<j and right[g]!=t: continue
                if j<k<=g and right[k-1]!=t: continue
                for z in R[k]:
                    if k<l or k>h:
                        if z!=t: continue
                    elif z==t: continue
                    if right.get(k-1,prev if k==0 else None)==z or right.get(k+1)==z: continue
                    if g<k<=j and left[k-1]!=z: continue
                    if k==g and j<g and left[j]!=z: continue
                    if k==j and g<j and right[g]!=t: continue
                    if min(L[k][t],170)!=min(R[k][z],170): continue
                    aa=u+[L[k][t]]
                    bb=v+[R[k][z]]
                    if not agree(aa,bb,rev): continue
                    if step+1==len(inside):
                        if sum(w>=83 for w in aa)>limit: continue
                        counts['interval']+=1
                    yield from dfs(step+1,left|{k:t},right|{k:z},aa,bb)
        for w,other,wa in dfs(0,{},{},[],[]):
            groups=[code[k:k+6] for k in range(0,48,6)]
            groups.insert(i,bytes(wa))
            sig=canonical(b''.join(groups))
            return counts,(j+30,g+30,w,other,list(sig))
    return counts,None

def run():
    start=cpu()
    p,r=data()[1]
    moves,_=allmoves(2,r)
    tasks=read('anchored')['rows']
    single='single' in sys.argv
    name='singlefresh.json' if single else 'anchoredpaths.json'
    if single:
        scores={(i,x,y):v for i,x,y,v,t,u in read('fresh')['rows']}
        tasks=[(i,x,y,[option for option,score in zip(options,scores.get((i,x,y),[])) if score[1]==1]) for i,x,y,options,*_ in tasks]
    rows=[]
    for fixed in [True,False]:
        for i,x,y,options,*_ in tasks:
            options=[row for row in options if row[-1]==fixed]
            if not options: continue
            args=p,i,moves[x-1],moves[y-1],options
            a,t=solve.timed(complete,*args,False,1 if single else 6,limit=30)
            b,u=solve.timed(complete,*args,True,1 if single else 6,limit=30)
            assert a==b
            rows.append([i,x,y,fixed,len(options),a[0],t,u,a[1]])
            if a[1]:
                print('possible',i,x,y,a,flush=True)
                save(name,dict(cpu=cpu()-start,rows=rows))
                return
    print(len(rows),sum((row[5] for row in rows),Counter()),cpu()-start)
    save(name,dict(cpu=cpu()-start,rows=rows))
if __name__=='__main__': run()

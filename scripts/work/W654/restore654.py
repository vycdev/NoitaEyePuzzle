"""Reinstate masked preparations. Resolve complete offered support."""
from common654 import data, cpu, solve, save, replace, restore
from join654 import index, panel_signatures
from residual654 import reduced
from audit654 import read, literal
from continuations import canonical, packet
from sat654 import insertions, one
from screen654 import panel
import forward654, reverse654

def all_ranks(p,r,i,j,sig):
    q=packet(p,sig)
    text,obs=panel(q,i,30)
    original=q['crib'][i]
    short=tuple(original[:j]+original[j+1:])
    trials=list(insertions(short[30:]))
    choices=set(z for g,t,z in trials)
    hits={}
    times=[]
    for rank,m in enumerate(r['offers'],1):
        a,u=solve.timed(forward654.solve_panel,text,q['glyphs'],i,obs,m,27,30,limit=30)
        b,v=solve.timed(reverse654.solve_panel,text,q['glyphs'],i,obs,m,27,30,limit=30)
        words,t=solve.timed(one,q,m,i,choices,limit=30)
        assert a.keys()==b.keys()
        supported={(g,t) for g,t,z in trials if z in words}
        assert supported=={(g,t) for z,g,t in a if obs[z]==short}
        for g,y in supported:
            key=a[obs.index(short),g,y]
            alt=replace(q,i,restore(short,g,y))
            literal(alt,m,key)
            solve.replay(alt,m,b[obs.index(short),g,y])
            hits[rank,g,y]=key
        times.append([u,v,t])
    return hits,times

def check(p,r,row,preps,rev):
    x,z=row['x'],row['panel']
    m,n=r['offers'][x-1],r['offers'][2-x]
    for e in preps: p=solve.change(p,e)
    q=reduced(p,z,[])
    A=index(q,m,rev)
    B=index(q,n,rev)
    common=sorted(A.keys()&B.keys())
    left=panel_signatures({k:A[k] for k in common},m,rev)
    right=panel_signatures({k:B[k] for k in common},n,rev)
    counts=[]
    memo={}
    for (f,k,j,g,t),_,_ in row['hits']:
        a=q['crib'][0][30:]
        a[f-30]=k
        b=restore(a[:j-30]+a[j-29:],g-30,t)
        if tuple(a) not in memo: memo[tuple(a)]=left(a)
        hits=memo[tuple(a)]&right(b)
        count=len(hits)
        if hits:
            for y in range(27):
                hits-=right(a[:j-30]+[y]+a[j-29:])
                if not hits: break
        counts.append([count,len(hits)])
        if hits:
            first,vals=min(hits)
            raw=vals+first
            groups=[raw[l:l+6] for l in range(0,54,6)]
            groups.insert(z,groups.pop(0))
            sig=canonical(b''.join(groups))
            return counts,(sig,a,b,j,g,t)
    return counts,None

def run():
    start=cpu()
    grids=data()
    records=read('masked')['rows']
    obj=[]
    for row in records:
        pair,x,z=row['pair'],row['x'],row['panel']
        p,r=grids[pair-1]
        preps=[(i,33 if pair==7 else 34,1) for i in row['masked']]
        a,u=solve.timed(check,p,r,row,preps,False,limit=30)
        b,v=solve.timed(check,p,r,row,preps,True,limit=30)
        assert a==b
        print(pair,x,z,a[0],bool(a[1]),u,v,flush=True)
        record=dict(pair=pair,x=x,panel=z,preps=preps,counts=a[0],cpu=[u,v])
        if a[1]:
            sig,before,after,j,g,t=a[1]
            for e in preps: p=solve.change(p,e)
            q=replace(p,z,p['crib'][z][:30]+before)
            fits,times=all_ranks(q,r,z,j,sig)
            assert {rank for rank,pos,token in fits if pos==j}=={x}
            assert sum(a!=b for a,b in zip(before,after))>=2
            assert sum(v!=w for row1,row2 in zip(grids[pair-1][0]['crib'],q['crib']) for v,w in zip(row1,row2))==2
            record['witness']=dict(before=before,after=after,trueGap=j,gap=g,token=t,sig=list(sig),
                support=sorted(fits),keyA=fits[x,j,before[j-30]],keyB=fits[3-x,g,t],timings=times)
        obj.append(record)
        save('restore.json',dict(cpu=cpu()-start,rows=obj))
        if a[1]: break
if __name__=='__main__': run()

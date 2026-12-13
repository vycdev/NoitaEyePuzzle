"""Replay saved substitution certificates without rerunning the searches."""
import json,time
from pathlib import Path
from trial import OUT,src,sources,ABC,parse,emit,RULES
from audit import wire,cells
from rotor import feasible,verify

def load(key):
    return json.loads((OUT/(key+'.json')).read_text())

def check_leaf(y,a,fix,t,p):
    # Independent forward max-plus evaluation of the priced relaxation.
    assert len(p)==len(y) and min(p)>=0
    score=sum(p)
    for i,r in enumerate(y):
        if r>=80 and fix.get(i)!=0:score+=4096-p[i] if fix.get(i)==1 else max(0,4096-p[i])
    for c in ABC:
        best={0:0}
        for i,r in enumerate(y):
            x,v=cells[a][r]
            if fix.get(i)==1:
                if x!=c:continue
                if v not in best:return
                best={(v+1)%4:best[v]+4096-p[i]}
            else:
                new=best.copy()
                for w,z in best.items():
                    val=z-p[i]+4096*(fix.get(i)!=0 and x==c and w==v)
                    u=(w+1)%4
                    if u not in new or new[u]<val:new[u]=val
                best=new
        score+=max(best.values())
    assert score<4096*t

def verify_saved(y,a,lo,hi,row):
    if row['proof'] is None:
        assert row['cost'] is None
        return [lo,hi]
    assert hi==lo+1
    t=len(y)-lo
    if row['proof'][0].startswith('W '):
        mask=row['proof'][0].split()[1]
        assert len(mask)==len(y) and set(mask)<=set('01') and mask.count('1')>=t
        assert feasible(y,a,list(map(int,mask))) and row['cost']==lo
        return [lo,lo]
    pending=[{}];n=0
    for line in row['proof']:
        node=pending.pop()
        tag,*values=line.split()
        if tag=='S':
            j=int(values[0])
            assert j not in node and 0<=j<len(y)
            pending.extend([{**node,j:b} for b in (0,1)])
        elif tag=='L':
            check_leaf(y,a,node,t,list(map(int,values)))
            n+=1
        else:
            assert tag=='F' and len(node)==len(y)
            assert sum(node.values())<t or not feasible(y,a,[node[i] for i in range(len(y))])
            n+=1
    assert not pending and n==int(row['info'][2]) and row['cost']==hi
    return [hi,hi]

if __name__=='__main__':
    tic=time.perf_counter()
    chart,Y=src.eyes()
    assert Y==wire()[1] and sum(map(len,Y))==1018
    trial=load('trial')
    assert all(len(trial['plants'][lang+r])==24 for lang in ['FI','EN'] for r in RULES)
    for r in RULES:
        for j,y in enumerate(Y):
            text,st=parse(y,r)
            assert all(st[k]==trial['panels'][r][j][k] for k in ('n','correct','longest','start'))
            assert emit(text,r)!=y
    book=sources()[0]['FI']
    for runs in [book,dict(src.books())['FI']]:
        widths=[]
        for t in runs:
            hits=[i for i,c in enumerate(t) if c=='G']
            widths.extend(d-a+1 for a,d in zip(hits,hits[3:]))
        print('min width for 4 G',min(widths))
        if runs is book:assert min(widths)>max(src.lens)
    for a in 'AB':
        assert load('cover')[a+'C']['missing']==[[cells[a].index(('G',3))]]*2
    print('packet attempts',[(r,max(x[0] for x in v['selected'])) for r,v in load('cover').items()],flush=True)
    branches=load('branch')
    for a,items in load('rotor').items():
        bounds=[]
        for j,(y,w) in enumerate(zip(Y,items)):
            s=' '.join(map(str,[*w['bound'],w['dual'],w['keep'],*w['prices']]))
            assert verify(y,a,s)==w
            b=w['bound']
            if a+str(j) in branches:
                b=verify_saved(y,a,*b,branches[a+str(j)])
            if a=='A' and j==2:
                new=verify_saved(y,a,*w['bound'],load('soft'))
                b=[max(new[0],b[0]),min(new[1],b[1])]
                assert b[0]<=b[1]
            bounds.append(b)
        print(a,bounds,list(map(sum,zip(*bounds))))
    print('verified',time.perf_counter()-tic)

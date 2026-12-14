import random
from main import X,COL,A,P,save,build,execute,relations
from phases import preamble,row

def verify(seed,law,deal):
    def nextv(n):
        nonlocal seed
        seed=(seed*A)%P
        if law:return round((n-1)*seed/P)
        return int(seed*n/P)
    deck=list(range(83))
    if deal:
        for i in reversed(range(1,83)):
            j=nextv(i+1)
            deck[i],deck[j]=deck[j],deck[i]
        return deck[-9:]
    return [nextv(83) for _ in range(9)]

build('exception')
lines=preamble()
panels={k:[x[k] for x in X] for j in range(1,len(COL)) for k in (j,-j)}
lines.append(str(len(panels)))
lines.extend(row(k,*v) for k,v in panels.items())
rng=random.Random(67310)
orders=[range(9)]+[rng.sample(range(9),9) for _ in range(1999)]
lines.extend(row(i,*v) for i,v in enumerate(orders))
n_draw=len(panels)*9*82*4
n_deal=sum(4*(75-(v[i] not in rest)) for v in panels.values() for i in range(9)
           for rest in [set(v[:i]+v[i+1:])] if len(rest)==8)
logs,seconds=execute('exception','\n'.join(lines)+'\n')
trials=set()
hits=[]
assert logs[0]=='plants 360'
for line in logs[1:]:
    trial,k,rev,law,deal,pos,y,seed=map(int,line.split()[1:])
    order=orders[trial][::1-2*rev]
    v=[panels[k][i] for i in order]
    assert v[pos]!=y
    v[pos]=y
    assert verify(seed,law,deal)==v
    trials.add(trial)
    rec=dict(trial=trial,k=k,rev=rev,law=law,deal=deal,position=pos,new=y,seed=seed)
    if not trial:rec['relations']=relations(abs(k),seed)
    hits.append(rec)
data=dict(draw_settings=n_draw,deal_settings=n_deal,controls=1999,control_events=len(trials-{0}),
          hit=0 in trials,p_if_hit=(1+len(trials-{0}))/2000,plants=360,hits=hits,seconds=seconds)
print(data)
save('exception.json',data)

from basis import lattice
from main import build,X,COL,execute,relations,save,A,P,state
from phases import row
import random,time,itertools

def schedules():
    for step in range(2,257):
        yield (0,0,1,[i*step for i in range(9)])
    for side in [1,-1]:
        for drop in (0,1):
            lengths=[len(x)-drop for x in X]
            gaps=lengths[:-1] if side==1 else lengths[1:]
            for r in (0,1):
                yield (side,r,r,list(itertools.accumulate([0]+gaps[::1-2*r])))

t=time.monotonic()
build('spaced')
panels={k:[x[k] for x in X] for j in range(1,len(COL)) for k in (j,-j)}
rng=random.Random(67312)
free=sorted(set(range(83))-set(COL[0]))
labels=[list(range(83)) for _ in range(2000)]
for perm in labels[1:]:
    for x,y in zip(free,rng.sample(free,len(free))):
        perm[x]=y
lines=[row(len(panels),len(labels))]
lines.extend(row(k,*v) for k,v in panels.items())
lines.extend(row(*d) for d in labels)
spec=list(schedules())
for i,(side,first,last,offsets) in enumerate(spec):
    lines.append(row(i,side,first,last,*(pow(A,k,P) for k in offsets)))
    for m in lattice(offsets=offsets):
        lines.extend(row(*r) for r in m)
    if i%32==0:print('Built basis through schedule',i,flush=True)

logs,elapsed=execute('spaced','\n'.join(lines)+'\n')
trials=set()
hits=[]
assert logs[-1].startswith('summary ')
for line in logs[:-1]:
    idx,k,trial,rev,law,seed=map(int,line.split()[1:])
    offsets=spec[idx][3]
    stream=[state(1+t,seed) for t in offsets]
    pred=[round(82*s/P) if law else (83*s//P) for s in stream]
    assert pred[::1-2*rev]==[labels[trial][x] for x in panels[k]]
    trials.add(trial)
    rec=dict(trial=trial,k=k,offsets=offsets,rev=rev,law=law,seed=seed)
    if not trial:rec['relations']=relations(abs(k),seed)
    hits.append(rec)
total,plants=map(int,logs[-1].split()[1:])
assert total==2000*196*(255+2)*4 and plants==len(spec)*100
data=dict(settings=total//2000,controls=1999,control_events=len(trials-{0}),schedules=len(spec),
          hit=0 in trials,p_if_hit=(1+len(trials-{0}))/2000,plants=plants,hits=hits,seconds=elapsed,wall_seconds=time.monotonic()-t)
print(data)
save('spaced.json',data)

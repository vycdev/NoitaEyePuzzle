from phases import preamble,row
from main import X, P, A, build, execute, save, relations
import random

def check(seed,law,deal,low,high):
    def nextv(n):
        nonlocal seed
        seed=(seed*A)%P
        if law==2:return int((seed*4.656612875e-10)*n)
        if law==1:return round((n-1)*seed/P)
        return int(seed*n/P)
    deck=list(range(low,high+1))
    if deal:
        for i in reversed(range(1,len(deck))):
            j=nextv(i+1)
            deck[i],deck[j]=deck[j],deck[i]
        return deck[-9:]
    return [low+nextv(len(deck)) for _ in range(9)]

build('ranges')
lines=preamble()
rng=random.Random(67306)
lens=list(map(len,X))
orders=[lens]+[rng.sample(lens,9) for _ in range(1999)]
lines.extend(row(i,*v) for i,v in enumerate(orders))
n=(min(lens)+1)*(256-max(lens))+min(lens)
logs,seconds=execute('ranges','\n'.join(lines)+'\n')
trials=set()
hits=[]
for line in logs:
    trial,rev,l,h,d,law,seed=map(int,line.split())
    assert check(seed,law,d,l,h)==orders[trial][::1-2*rev]
    trials.add(trial)
    rec=dict(trial=trial,reverse=rev,low=l,high=h,deal=d,law='FRD'[law],seed=seed)
    if not trial:rec['relations']=relations(0,seed)
    hits.append(rec)
data=dict(intervals=n,settings=10*n,controls=1999,control_events=len(trials-{0}),
          hit=0 in trials,p_if_hit=(1+len(trials-{0}))/2000,plants=218*2*32,hits=hits,seconds=seconds)
print(data)
save('ranges.json',data)

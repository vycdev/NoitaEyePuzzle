from phases import preamble,row
from main import S,A,P,X,COL,shuffle,build,execute,save,relations
import random

def forward(deck,seed,prev,mode,law,deal):
    def draw(n):
        nonlocal seed
        seed=(seed*A)%P
        if law:return round(seed*(n-1)/P)
        return seed*n//P
    n=82 if 1<=mode<=3 else 83
    if deal:
        cards=list(range(n))
        for i in reversed(range(1,n)):
            j=draw(i+1)
            cards[i],cards[j]=cards[j],cards[i]
        cards=iter(cards[-9:])
    out=[]
    rejections=[]
    for i,last in enumerate(prev):
        d=deck.copy()
        p=d.index(last)
        if mode==1:d.pop(p)
        if mode==2:
            d[p]=d[-1]
            d.pop()
        if mode==3:d=d[p+1:]+d[:p]
        x=d[next(cards) if deal else draw(n)]
        while mode==4 and x==last:
            rejections.append(i)
            x=d[draw(83)]
        out.append(x)
    return out,rejections

build('contexts')
lines=preamble()
d=shuffle(S)
decks=[list(range(83)),d,list(map(d.index,range(83)))]
lines.extend(row(*(deck.index(i) for i in range(83))) for deck in decks)
panels={k:([x[k] for x in X],[x[k-1] for x in X]) for j in range(1,len(COL)) for k in (j,-j)}
lines.append(str(len(panels)))
lines.extend(row(k,*v,*prev) for k,(v,prev) in panels.items())
rng=random.Random(67308)
orders=[range(9)]+[rng.sample(range(9),9) for _ in range(1999)]
lines.extend(row(i,*v) for i,v in enumerate(orders))
logs,seconds=execute('contexts','\n'.join(lines)+'\n')
trials=set()
hits=[]
assert logs[0].startswith('plants ') and logs[-1].startswith('total ')
for line in logs[1:-1]:
    trial,k,deck,rev,mode,law,deal,u,w,seed=map(int,line.split()[1:])
    order=orders[trial][::1-2*rev]
    v,prev=([q[i] for i in order] for q in panels[k])
    assert forward(decks[deck],seed,prev,mode,law,deal)==(v,sorted(i for i in [u,w] if i>=0))
    trials.add(trial)
    rec=dict(trial=trial,k=k,deck=deck,rev=rev,mode=mode,law=law,deal=deal,skip=[u,w],seed=seed)
    if not trial:rec['relations']=relations(abs(k),seed)
    hits.append(rec)
total=int(logs[-1].split()[1])
assert total%len(orders)==0
data=dict(settings=total//len(orders),controls=1999,control_events=len(trials-{0}),
          hit=0 in trials,p_if_hit=(1+len(trials-{0}))/2000,plants=int(logs[0].split()[1]),hits=hits,seconds=seconds)
print(data)
save('contexts.json',data)

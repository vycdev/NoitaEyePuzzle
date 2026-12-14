from collections import Counter,defaultdict
import random
from phases import preamble,row
from main import S,P,X,COL,shuffle,state,build,execute,save,relations

def series():
    panels=defaultdict(list)
    def windows(v,kind):
        for i in range(len(v)-8):
            panels[tuple(v[i:i+9])].append(f'{kind}:{i}')
    for j in range(1,len(COL)):
        for k in (j,-j):
            panels[tuple(x[k] for x in X)].append('primary:'+str(k))
    old=set(panels)
    for i,x in enumerate(X):
        windows(x[1:],'body'+str(i))
    for j in range(4):
        for r in range(26):
            positions=[((len(x)-1)//26-j)*26+r for x in X]
            if all(0<k<len(x) for k,x in zip(positions,X)):
                panels[tuple(x[k] for k,x in zip(positions,X))].append(f'row{j}:{r}')
    # Prefix tuples represent nodes. Insertion order gives preorder for
    # these messages only when sibling branches are contiguous. Recurse
    # explicitly so the same logic works on interleaved input.
    count=Counter(tuple(x[1:k+1]) for x in X for k in range(1,len(x)))
    split=[next(k for k in range(1,len(x)) if count[tuple(x[1:k+1])]==1) for x in X]
    for b in range(-8,9):
        if all(0<k+b<len(x) for k,x in zip(split,X)):
            panels[tuple(x[k+b] for k,x in zip(split,X))].append('split:'+str(b))
    children=defaultdict(list)
    for node,n in count.items():
        if n>1:children[node[:-1]].append(node)
    def preorder(root):
        for q in children[root]:
            yield q
            yield from preorder(q)
    pre=list(preorder(()))
    for name,nodes in [('pre',pre),('bfs',sorted(pre,key=len))]:
        windows([q[-1] for q in nodes],name)
    for d in (1,-1):
        v=[]
        for k in range(1,len(COL)):
            v.extend(dict.fromkeys(x[d*k] for x in X))
        windows(v,'compressed'+str(d))
    return panels,old,split

def pack_window(n,back,law,reset,rev,offset):
    deck=shuffle(S)[:n]
    stream=deck[:]
    start=list(range(83)) if n==83 else deck[:]
    step=0
    while len(stream)<offset+9:
        if reset:deck=start[:]
        for j in reversed(range(1,n)):
            s=state(-step if back else 83+step)
            k=round(j*s/P) if law else int((j+1)*s/P)
            step+=1
            deck[k],deck[j]=deck[j],deck[k]
        stream.extend(deck)
    return stream[offset:offset+9][::1-2*rev]

def replay(z,law,deal,rev):
    deck=list(range(83))
    for t in range(1,83 if deal else 10):
        s=state(t,z)
        n=84-t if deal else 83
        j=round((n-1)*s/P) if law else int(n*s/P)
        if deal:deck[83-t],deck[j]=deck[j],deck[83-t]
        else:deck[73+t]=j
    return deck[74:][::1-2*rev]

def run():
    build('frames')
    panels,old,split=series()
    data=list(panels)
    assert COL[0] not in panels
    rng=random.Random(67314)
    free=sorted(set(range(83))-set(COL[0]))
    labels=[list(range(83)) for _ in range(2000)]
    for perm in labels[1:]:
        for x,y in zip(free,rng.sample(free,len(free))):
            perm[x]=y
    lines=preamble()+[row(len(panels),len(labels))]
    lines.extend(row(int(v not in old),*v) for v in data)
    lines.extend(row(*d) for d in labels)
    logs,seconds=execute('frames','\n'.join(lines)+'\n')
    trials=set()
    hits=[]
    samples=0
    for line in logs[:-1]:
        kind,text=line.split(' ',1)
        if kind=='sample':
            *spec,key=map(int,text.split())
            pred=pack_window(*spec)
            assert sum(x<<(7*(8-j)) for j,x in enumerate(pred))==key
            samples+=1
            continue
        trial,i,*params=map(int,text.split())
        v=[labels[trial][x] for x in data[i]]
        if kind=='pack':
            assert pack_window(*params)==v
        else:
            law,deal,rev,z=params
            assert replay(z,law,deal,rev)==v
        trials.add(trial)
        rec=dict(trial=trial,origins=panels[data[i]],labels=v,kind=kind,params=params)
        if not trial and kind=='all':rec['stream']=relations(0,z)
        hits.append(rec)
    assert logs[-1].startswith('summary ')
    nw,tests=map(int,logs[-1].split()[1:])
    assert nw==2*8*(257*(74+83)-16) and samples==32
    assert tests==len(labels)*sum(4*(1+(len(set(v))==9)) for v in panels if v not in old)
    out=dict(split=split,labels=len(panels),primary=len(old),
             sources=Counter(name.split(':')[0] for names in panels.values() for name in names),
             all_phase_tests=tests//len(labels),windows=nw,comparisons=nw*len(panels),samples=samples,
             controls=1999,control_events=len(trials-{0}),hit=0 in trials,p_if_hit=(1+len(trials-{0}))/2000,
             hits=hits,seconds=seconds)
    print(out)
    save('frames.json',out)

if __name__=='__main__':run()

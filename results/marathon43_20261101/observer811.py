"""Observer A: explicit state machines, table iteration and Moore refinement."""
import itertools, random
from collections import deque

def words(a,limit=5):
    return [list(w) for n in range(limit+1) for w in itertools.product(range(a),repeat=n)]

def specifications():
    r=random.Random(81143001); out=[]
    for m in ((2,2),(2,3),(3,2),(3,3)):
        n=sum(m); names=[list(range(n))]
        for _ in range(2):
            x=list(range(n)); r.shuffle(x); names.append(x)
        for k,labels in enumerate(names):
            for model in ('RL','PC'):
                out.append(dict(id=f'S1-{m[0]}{m[1]}-{k}-{model}',screen='S1',model=model,sizes=list(m),labels=labels))
    r=random.Random(81143002); names=[list(range(12))]
    for _ in range(2):
        x=list(range(12));r.shuffle(x);names.append(x)
    for k,labels in enumerate(names):
        for model in ('P','ER'):
            out.append(dict(id=f'S2-{k}-{model}',screen='S2',model=model,sizes=[],labels=labels))
    return out

def state_space(s):
    if s['model']=='RL':return [[-1,-1]]+[[a,j] for a,m in enumerate(s['sizes']) for j in range(m)]
    if s['model']=='PC':return [list(q) for q in itertools.product(*[range(m) for m in s['sizes']])]
    return [[q,p] for q in range(3) for p in range(2)]

def step(s,state,a,fault=None):
    model=s['model']; labels=s['labels']
    if model in ('RL','PC'):
        m=s['sizes'];off=sum(m[:a])
        if model=='RL':
            k=(state[1]+1)%m[a] if state[0]==a else 0
            if fault=='double' and state[0]==a:k=state[1]
            after=[a,k]; emitted=k
        else:
            emitted=state[a];after=state.copy();after[a]=(after[a]+1)%m[a]
        if fault=='order':emitted=(emitted+1)%m[a]
        return labels[off+emitted],after
    q,p=state
    def perm(x):
        if a in (0,1):return {0:0,1:2,2:1}[x]
        return ({0:2,1:1,2:0} if fault=='composition' else {0:1,1:0,2:2})[x]
    emitq=perm(q) if fault=='order' else q
    y=labels[2*(3*p+a)+int(a==0 and emitq==2)]
    return y,[0 if model=='ER' else perm(q),1-p]

def trace(table,start,w):
    states=[start];outputs=[]
    for a in w:
        y,start=table[start][a];outputs.append(y);states.append(start)
    return dict(start=states[0],word=w,outputs=outputs,states=states)

def decode(s,ys):
    inv={v:i for i,v in enumerate(s['labels'])}
    if s['screen']=='S2':return [(inv[y]//2)%3 for y in ys]
    cut=s['sizes'][0];return [int(inv[y]>=cut) for y in ys]

def partition(table):
    classes=[0]*len(table)
    while True:
        seen={};new=[]
        for row in table:
            sig=tuple((y,classes[t]) for y,t in row)
            if sig not in seen:seen[sig]=len(seen)
            new.append(seen[sig])
        if new==classes:return new
        classes=new

def separators(table,restricted=False):
    out=[]
    for s in range(len(table)):
        row=[]
        for t in range(len(table)):
            todo=deque([(s,t,0,[])]);seen={(s,t,0)};answer=None
            while todo:
                x,y,g,w=todo.popleft()
                for a in ([g] if restricted else range(len(table[0]))):
                    u,i=table[x][a];v,j=table[y][a];ww=w+[a]
                    if u!=v:answer=ww;break
                    key=(i,j,1-g if restricted else 0)
                    if key not in seen:seen.add(key);todo.append((*key,ww))
                if answer is not None:break
            row.append(answer)
        out.append(row)
    return out

def histories(table):
    seen={0:[]};todo=deque([0])
    while todo:
        s=todo.popleft()
        for a,(_,t) in enumerate(table[s]):
            if t not in seen:seen[t]=seen[s]+[a];todo.append(t)
    return [seen.get(s) for s in range(len(table))]

def packet_recipes(screen):
    if screen=='S1':
        return [dict(source=[0,1]+f+[0,0,1,1]+z,opening=[0,2],block=[4,8]) for f,z in (([0,0],[0,1,0,1]),([1,1],[1,0,1,0]),([0,1],[0,0,1,1]))]
    return [dict(source=h+[0,1,0,1]+z,opening=[0,1],block=[2,6]) for h in ([0,0],[0,2]) for z in ([0,1],[0,0])]

def make(s,fault=None):
    states=state_space(s);a=2 if s['screen']=='S1' else 3
    table=[]
    for state in states:
        row=[]
        for x in range(a):
            y,nxt=step(s,state,x,fault);row.append([y,states.index(nxt)])
        table.append(row)
    traces=[]
    for start in range(len(states)):
        for w in words(a):
            t=trace(table,start,w);t['decoded']=decode(s,t['outputs']);traces.append(t)
    classes=partition(table)
    mergers=[[i,j,x,table[i][x][1],table[j][x][1]] for i in range(len(states)) for j in range(i+1,len(states)) for x in range(a) if classes[i]!=classes[j] and classes[table[i][x][1]]==classes[table[j][x][1]]]
    packets=[]
    for recipe in packet_recipes(s['screen']):
        t=trace(table,0,recipe['source']);t['decoded']=decode(s,t['outputs'])
        packets.append(dict(**recipe,trace=t))
    result=dict(**s,states=states,table=table,partition=classes,mergers=mergers,separators=separators(table),histories=histories(table),traces=traces,packets=packets)
    if s['screen']=='S2':result['restricted_separators']=separators(table,True)
    return result

def catalog():return [make(s) for s in specifications()]

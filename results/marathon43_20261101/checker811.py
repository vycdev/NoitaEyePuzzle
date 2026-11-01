"""B: prefix/run-count physical observer; independent pair-language oracle.

No import of observer811. Specification constants are deliberately repeated.
"""
import itertools, random
from collections import deque

def specifications():
    items=[];rng=random.Random(81143001)
    for x,y in ((2,2),(2,3),(3,2),(3,3)):
        names=[list(range(x+y))]
        for k in range(2):
            v=list(range(x+y));rng.shuffle(v);names.append(v)
        for k,v in enumerate(names):
            for law in ('RL','PC'):items.append(dict(id=f'S1-{x}{y}-{k}-{law}',screen='S1',model=law,sizes=[x,y],labels=v))
    rng=random.Random(81143002);names=[list(range(12))]
    for k in range(2):
        v=list(range(12));rng.shuffle(v);names.append(v)
    for k,v in enumerate(names):
        for law in ('P','ER'):items.append(dict(id=f'S2-{k}-{law}',screen='S2',model=law,sizes=[],labels=v))
    return items

def states(s):
    if s['model']=='RL':return [[-1,-1]]+[[a,j] for a in (0,1) for j in range(s['sizes'][a])]
    if s['model']=='PC':return [[j,k] for j in range(s['sizes'][0]) for k in range(s['sizes'][1])]
    return [[q,p] for q in (0,1,2) for p in (0,1)]

def physical(s,start,w):
    ss=states(s);initial=ss[start];ys=[];path=[start];model=s['model'];labels=s['labels']
    for n,a in enumerate(w):
        if model=='RL':
            begin=n
            while begin>0 and w[begin-1]==a:begin-=1
            run=n-begin+1
            phase=((initial[1]+run) if begin==0 and initial[0]==a else run-1)%s['sizes'][a]
            final=[a,phase];out=labels[sum(s['sizes'][:a])+phase]
        elif model=='PC':
            phase=(initial[a]+w[:n].count(a))%s['sizes'][a]
            final=[(initial[b]+w[:n+1].count(b))%s['sizes'][b] for b in (0,1)]
            out=labels[sum(s['sizes'][:a])+phase]
        else:
            # Compose the literal maps from scratch over the entire prefix.
            q=initial[0]
            for b in w[:n]:
                q=0 if model=='ER' else ((0,2,1) if b!=2 else (1,0,2))[q]
            p=(initial[1]+n)%2
            out=labels[6*p+2*a+(1 if q==2 and a==0 else 0)]
            final=[0 if model=='ER' else ((0,2,1) if a!=2 else (1,0,2))[q],(p+1)%2]
        ys.append(out);path.append(ss.index(final))
    if s['screen']=='S1':decoded=[0 if labels.index(y)<s['sizes'][0] else 1 for y in ys]
    else:decoded=[(labels.index(y)%6)//2 for y in ys]
    return dict(start=start,word=w,outputs=ys,states=path,decoded=decoded)

def table_for(s):
    return [[[physical(s,i,[a])['outputs'][0],physical(s,i,[a])['states'][-1]] for a in range(2 if s['screen']=='S1' else 3)] for i in range(len(states(s)))]

def pair_oracle(table,restricted=False):
    # Each pair-language product is finite; a reachable unequal output is a
    # certificate. Exhausted reachable products certify equivalence all-length.
    n=len(table);result=[]
    for i in range(n):
        line=[]
        for j in range(n):
            layer=[(i,j,0,[])];visited={(i,j,0)};answer=None
            while layer and answer is None:
                following=[]
                for p,q,g,w in layer:
                    for a in (range(len(table[p])) if not restricted else (g,)):
                        op,np=table[p][a];oq,nq=table[q][a]
                        if op!=oq:answer=w+[a];break
                        k=(np,nq,1-g if restricted else 0)
                        if k not in visited:visited.add(k);following.append((*k,w+[a]))
                    if answer is not None:break
                layer=following
            line.append(answer)
        result.append(line)
    return result

def partition_for(sep):
    reps=[];classes=[]
    for i in range(len(sep)):
        match=next((k for k,r in enumerate(reps) if sep[i][r] is None),None)
        if match is None:match=len(reps);reps.append(i)
        classes.append(match)
    return classes

def histories_for(table):
    # Exhaust finite words in length/lex order until every reachable state is
    # discovered; a separate closure test terminates without unreachable guesses.
    seen={0:[]};frontier=[0]
    while frontier:
        nxt=[]
        for i in frontier:
            for a in range(len(table[i])):
                j=table[i][a][1]
                if j not in seen:seen[j]=seen[i]+[a];nxt.append(j)
        frontier=nxt
    return [seen.get(i) for i in range(len(table))]

def recipes(screen):
    if screen=='S1':
        return [dict(source=list(map(int,t)),opening=[0,2],block=[4,8]) for t in ('010000110101','011100111010','010100110011')]
    return [dict(source=list(map(int,h+'0101'+z)),opening=[0,1],block=[2,6]) for h in ('00','02') for z in ('01','00')]

def make(s):
    st=states(s);table=table_for(s);sep=pair_oracle(table);classes=partition_for(sep)
    a=len(table[0]);ww=[list(t) for length in range(6) for t in itertools.product(range(a),repeat=length)]
    mergers=[]
    for i,j in itertools.combinations(range(len(st)),2):
        for x in range(a):
            u=table[i][x][1];v=table[j][x][1]
            if classes[i]!=classes[j] and classes[u]==classes[v]:mergers.append([i,j,x,u,v])
    out=dict(**s,states=st,table=table,partition=classes,mergers=mergers,separators=sep,histories=histories_for(table),traces=[physical(s,i,w) for i in range(len(st)) for w in ww],packets=[dict(**p,trace=physical(s,0,p['source'])) for p in recipes(s['screen'])])
    if s['screen']=='S2':out['restricted_separators']=pair_oracle(table,True)
    return out

def catalog():return [make(s) for s in specifications()]

def canonical(w):
    names={};out=[]
    for x in w:
        if x not in names:names[x]=len(names)
        out.append(names[x])
    return out

def errors(cases,expected):
    e=[];actual=[c['id'] for c in cases]
    if actual!=[s['id'] for s in expected]:e.append('count_or_missing_or_order')
    domain={s['id']:s for s in expected}
    for c in cases:
        name=c['id']
        if name not in domain:e.append(name+':extra');continue
        reference=make(domain[name])
        for k in reference:
            if c.get(k)!=reference[k]:e.append(name+':'+k)
        for t in c['traces']:
            if any(x==y for x,y in zip(t['outputs'],t['outputs'][1:])):e.append(name+':adjacent_double');break
            if t['decoded']!=t['word']:e.append(name+':failed_inversion');break
        for p in c['packets']:
            b,en=p['block'];pattern=canonical(p['trace']['outputs'][b:en])
            if pattern!=([0,1,2,3] if c['screen']=='S1' else [0,1,0,1]):e.append(name+':block_preservation')
    return sorted(set(e))

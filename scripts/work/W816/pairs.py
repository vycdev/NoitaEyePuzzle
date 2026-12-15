"""W816. Public inputs, generator, physical and inverse decisions."""
import sys
import types
from pathlib import Path
from collections import defaultdict, Counter
from random import Random
from time import process_time, monotonic
import json

# Load W804 with its W790 adapter's output redirection pointed here.
HERE=Path(__file__).resolve().parent
old=HERE.parent/'W804'
sys.path.insert(1,str(old))
M=types.ModuleType('model')
sys.modules['model']=M
path=old/'model.py'
M.__file__=str(path)
source=path.read_text().replace('work_W804','work_W816').replace('results/work/W804','results/work/W816')
exec(compile(source,str(path),'exec'),M.__dict__)
from model import B,L,D,I,IDS,GEN,OUT,ROOT,save,lengths
from decision import process,decide
import verify as V
assert __debug__ and GEN.name=='work_W816' and OUT.name=='W816'
bits,members=D.bits,D.members

def rng(*parts):
    return Random('/'.join(map(str,(816,)+parts)))

def packets(wires):
    for i in range(8):
        p=list(range(83))
        rng('body',i).shuffle(p)
        yield 'R'+str(i),[[w[0]]+[p[a] for a in w[1:]] for w in wires],B.decks()
    for i in range(8):
        p=list(range(74))
        rng('head',i).shuffle(p)
        yield 'H'+str(i),wires,{k:tuple(v[t] for t in p)+v[74:] for k,v in B.decks().items()}
    yield 'eyes',wires,B.decks()

def public():
    I.prepare(True)
    w=L.eye_wires()
    assert w==M.K.load_wires()==V.source() and [len(x)-1 for x in w]==lengths
    for a,c in ((0,25),(6,21)):
        assert len({tuple(x[1:c]) for x in w[a:a+3]})==1
        assert len({x[c] for x in w[a:a+3]})==3
    return w,M.splits(w)

def signs(H,e,d):
    return H,[(-e*v-d)%30 for v in H]

def emit(c,head,js,r,U,V):
    # Work forward on printed cards, rebuilding the list after each letter.
    w=list(head)
    g=c.B[0] if c.frame==1 else w[-1]
    h=None
    for t,j in enumerate(js):
        row=r if not t else (U[g]-V[h]+c.tape[t])%30
        deck=list(c.B)
        deck.remove(g)
        h,g=g,deck[c.Q[row][c.C[j]]]
        w.append(g)
    return w

def read(c,w,ys,r,U,V):
    first=c.B[0] if c.frame==1 else w[c.frame-1]
    history=[first]+w[c.frame:]
    js=[]
    for t,y in enumerate(ys):
        g=history[t]
        row=r if not t else (U[g]-V[history[t-1]]+c.tape[t])%30
        j=c.D[row][y]
        if j<0:break
        js.append(j)
    assert emit(c,w[:c.frame],js,r,U,V)==w[:c.frame+len(js)]
    return js

def replay(c,wires,ys,r,U,V,expected=None):
    assert 0<=r<=30 and all(0<=x<30 for x in list(U)+list(V))
    for p,(w,seq) in enumerate(zip(wires,ys)):
        js=read(c,w,seq,r,U,V)
        assert len(js)==len(seq) and (expected is None or js==expected[p])

def literal(c,wires,ys):
    results=[]
    for word in L.KEYS:
        alpha,H=M.key(c,word)
        direct=[None]*83
        for slot,g in enumerate(c.B):
            direct[g]=ord((word*83)[slot])%30
        assert H==direct
        for e in (1,-1):
            texts,complete=[],[]
            for p,(w,y) in enumerate(zip(wires,ys)):
                js=read(c,w,y,30,*signs(H,e,0))
                # Try every letter forward, through the first illegal emission.
                prev=c.B[0] if c.frame==1 else w[2]
                older=None
                for t,v in enumerate(w[c.frame:]):
                    a=30 if t==0 else (direct[prev]+e*direct[older]+c.tape[t])%30
                    deck=[g for g in c.B if g!=prev]
                    hits=[l for l,col in enumerate(c.C) if deck[c.Q[a][col]]==v]
                    assert hits==js[t:t+1]
                    if not hits:break
                    older,prev=prev,v
                texts.append(''.join(alpha[j] for j in js))
                if len(js)==len(y):complete.append(B.PANELS[p])
            results.append([word,e,texts,complete])
    return results

def inverse(c,wires,ys):
    m=c.A
    rows=[bits(a for a in range(m) if c.D[a][y]>=0) for y in range(82)]
    full=(1<<m)-1
    R=set(range(m+1))
    routes=defaultdict(list)
    for p,(w,y) in enumerate(zip(wires,ys)):
        R &= {r for r in range(m+1) if c.D[r][y[0]]>=0}
        seq=[c.B[0] if c.frame==1 else w[2]]+w[c.frame:]
        for t in range(1,len(y)):
            shift=c.tape[t]
            mask=rows[y[t]]
            allowed=((mask>>shift)|(mask<<(m-shift)))&full
            routes[seq[t],seq[t-1]].append((p,t+c.frame,allowed))
    edges={}
    for key,events in routes.items():
        mask=full
        for p,col,S in events:mask&=S
        edges[key]=mask
    return R,edges,routes

def forward(c,wires):
    # Physical list with g removed. Enumerate r and j first, test every
    # prospective fixed residue by looking up its row on each occurrence.
    f,m=c.frame,c.A
    values=[{row[k] for k in c.C} for row in c.Q]
    emitted={}
    reset=set(range(m+1))
    constraints={}
    for w in reversed(wires):
        initial=c.B[0] if f==1 else w[2]
        for i in range(len(w)-1,f-1,-1):
            g=w[i-1] if i>f else initial
            if g not in emitted:
                deck=list(c.B)
                deck.remove(g)
                emitted[g]=[{deck[y] for y in row} for row in values]
            if i==f:
                reset &= {r for r,outputs in enumerate(emitted[g]) if w[i] in outputs}
            else:
                h=w[i-2] if i>f+1 else initial
                cur=constraints.setdefault((g,h),set(range(m)))
                cur.intersection_update({x for x in range(m) if w[i] in emitted[g][(x+c.tape[i-f])%m]})
    return reset,constraints

def groups(c,wires,ys):
    R,edges,events=inverse(c,wires,ys)
    R2,rev=forward(c,wires)
    assert R2==R and edges=={key:bits(vals) for key,vals in rev.items()}
    return R,edges,rev,events

def shared(p,m,n,edges,rev,e,d,limits=(5,5)):
    assert edges=={k:bits(v) for k,v in rev.items()}
    data=[f'{n} {m} {len(edges)} {e} {d} {limits[0]} {limits[1]}']
    data.extend(f'{g} {h} {s}' for (g,h),s in edges.items())
    data.extend(f'{g} {h} {bits(s)}' for (g,h),s in rev.items())
    p.stdin.write('\n'.join(data)+'\n')
    p.stdin.flush()
    code,ns,nc,ta,tb,anchor,*values=p.stdout.readline().split()
    z=dict(status={'0':'proof','1':'yes','-1':'UNKNOWN'}[code],nodes=int(ns),checked=int(nc),
           a=float(ta),b=float(tb),anchor=int(anchor))
    if code=='0':assert ns==nc
    if code!='1':return z,None
    H=list(map(int,values))
    assert len(H)==n and all((H[g]+e*H[h]+d)%m in S for (g,h),S in rev.items())
    return z,H

def independent(p,m,n,edges,rev,limits=(5,5)):
    left={(g,h+n):s for (g,h),s in edges.items()}
    right={(g,h+n):s for (g,h),s in rev.items()}
    z,sol=decide(p,m,left,right,limits)
    z['status']=z.pop('F')
    if sol is None:return z,None
    U=[sol.get(x,0) for x in range(n)]
    V=[sol.get(x+n,0) for x in range(n)]
    assert all((U[g]-V[h])%m in s for (g,h),s in rev.items())
    return z,(U,V)

def inspect(c,wires,events,rev):
    by=defaultdict(set)
    for (g,h),events1 in events.items():
        for p,i,_ in events1:by[g,i].add(h)
    return dict(pairs=len(events),n=sum(map(len,events.values())),repeated=sum(len(l)>1 for l in events.values()),
                different=sum(len(x)>1 for x in by.values()),widths=Counter(map(len,rev.values())),
                empty=[[g,h,events[g,h]] for (g,h),s in rev.items() if not s])

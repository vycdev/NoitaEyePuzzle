"""A: sparse nonzero tape, chronological control; direct modular inverse."""
def reset(m): return dict(q=m['start'],h=0,l=m['start']==-1,p=0,t={})
def step(s,m):
    if not s['l']:
        w,d,q=m['table'][s['q']][s['t'].get(s['h'],0)]
        if w: s['t'][s['h']]=w
        else: s['t'].pop(s['h'],None)
        s['h']+=d;s['q']=q;s['l']=q==-1

def snap(s): return dict(q=s['q'],h=s['h'],l=s['l'],p=s['p'],t=sorted([[k,v] for k,v in s['t'].items()]))
def image(a,l,mode):
    if not l or mode=='suppress': return a
    if mode=='collision': return 0 if a<2 else a
    return 1-a if a<2 else a

def forward(x,m,A,N,mode='law',base=False):
    s=reset(m); wire=[]; path=[snap(s)]
    for a in x:
        old=s['l']
        if not base: step(s,m)
        b=a if base else image(a,old if mode=='late' else s['l'],mode)
        c=(s['p']+1+b)%N;s['p']=c;wire.append(c);path.append(snap(s))
    return wire,path

def inverse(wire,m,A,N,mode='law',base=False):
    s=reset(m); x=[]; choices=[];path=[snap(s)]
    for c in wire:
        if not base: step(s,m)
        b=(c-s['p']-1)%N
        if base: cand=[b] if b<A else []
        elif mode=='collision' and s['l']:
            cand=[0,1] if b==0 else ([b] if 2<=b<A else [])
        else: cand=[1-b if s['l'] and b<2 else b] if b<A else []
        a=cand[0] if cand else 0;x.append(a);choices.append(cand)
        s['p']=(s['p']+1+a)%N if mode=='inverseupdate' and not base else c
        path.append(snap(s))
    return x,choices,path

def classify(t):
    if t['start']==-1: return dict(verdict='DIFFERENT',halt=0,proof='initial halt')
    if t['id'].startswith('T'):
        w,d,q=t['table'][0][0]
        return dict(verdict='DIFFERENT' if q==-1 else 'EQUIVALENT',halt=1 if q==-1 else None,proof='blank halt' if q==-1 else 'fresh blanks')
    h={'H2':2,'H4':4,'PERIOD2':None,'DRIFT2':None}[t['id']]
    return dict(verdict='DIFFERENT' if h else 'EQUIVALENT',halt=h,proof={'H2':'two-step chain','H4':'four-step chain','PERIOD2':'two-step cycle','DRIFT2':'right drift'}[t['id']])

def observe(row,m):
    d=classify(m['machine']);h=d['halt']; x=row['canonical'];p=q=0; ew=[];eb=[]; latch=[]
    for i,a in enumerate(x,1):
        l=h is not None and i>=max(1,h);b=1-a if l and a<2 else a
        p=(p+1+a)%m['N'];q=(q+1+b)%m['N'];eb.append(p);ew.append(q);latch.append(l)
    return eb,ew,latch,d

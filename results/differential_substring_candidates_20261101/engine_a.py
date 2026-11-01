"""A: chronological offset registers, dictionary wire inverse, DFA propagation."""
from common import rho,dfa,grouping
ATLAS={}
def atlas(q,m):
    key=tuple(q['rho'])
    if key not in ATLAS:
        ATLAS[key]={v:i for i,v in enumerate(q['rho'])}; m.add(coord=2*q['N'])
    return ATLAS[key]

def forward(q,source,s,m,mutant='none'):
    m.add(occ=1,coord=2)
    A,N=q['A'],q['N']; names=q['rho']; p=q['p0']; states=[[s,p]]; wire=[]
    for a in source:
        b=(a+s)%A if mutant=='M1' else (a-s)%A
        p=(p+1+b)%N; s=b if mutant=='M2' else a
        wire.append(names[p]); states.append([s,p]); m.add(coord=7,transitions=1)
    return dict(wire=wire,states=states)

def inverse(q,wire,s,m):
    m.add(occ=1,coord=2)
    inv=atlas(q,m); p=q['p0']; states=[[s,p]]; word=[]
    for y in wire:
        z=inv.get(y)
        if z is None: return dict(source=None,states=states)
        b=(z-p-1)%q['N']
        if b>=q['A']: return dict(source=None,states=states)
        s=(s+b)%q['A']; p=z; word.append(s); states.append([s,p]); m.add(coord=7,transitions=1)
    return dict(source=word,states=states)

def decode(q,m,mutant='none',cap=None):
    inv=atlas(q,m)
    m.add(coord=len(q['wire']))
    p=q['p0']; digits=[]
    for y in q['wire']:
        if y not in inv: return dict(query=q,valid=False,paths=[],candidates=[])
        z=inv[y]; b=(z-p-1)%q['N']; p=z
        if b>=q['A']: return dict(query=q,valid=False,paths=[],candidates=[])
        digits.append(b)
    tab=q['dfa']; paths=[]
    for index,(s,start) in enumerate(q['I']):
        if cap is not None and index>=cap: break
        # This IS the candidate inverse/source construction, counted once.
        m.add(occ=1,coord=2); register=s; state=start; word=[]; grammar=[state]
        for b in digits:
            register=(register+b)%q['A']; word.append(register)
            state=tab[state][register]; grammar.append(state); m.add(coord=6,grammar=1,transitions=1)
        replay=forward(q,word,s,m,mutant)
        recovered=inverse(q,replay['wire'],s,m)
        paths.append(dict(initial=[s,start],source=word,grammar=grammar,accepted=state in q['F'],replay=replay,inverse=recovered))
    return dict(query=q,valid=True,paths=paths,candidates=grouping(paths,m))

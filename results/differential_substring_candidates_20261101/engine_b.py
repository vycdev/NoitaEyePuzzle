"""B: product-relation transition table, coordinate vectors and inverse tables."""
from common import rho,dfa,grouping
ATLASES={}
RELATIONS={}
def atlas(q,m):
    key=tuple(q['rho'])
    if key not in ATLASES:
        N=q['N']; v={}
        for i,y in enumerate(q['rho']): v[y]=i
        ATLASES[key]=v; m.add(coord=2*N)
    return ATLASES[key]

def physical(q,word,initial,m):
    A,N=q['A'],q['N']; p=q['p0']; previous=initial; loc=[p]; registers=[initial]
    m.add(occ=1,coord=2)
    for letter in word:
        digit=(letter+A-previous)%A
        loc.append((loc[-1]+digit+1)%N); registers.append(letter); previous=letter
        m.add(coord=7,transitions=1)
    names=q['rho']
    return dict(wire=[names[x] for x in loc[1:]],states=[list(x) for x in zip(registers,loc)])

def recover(q,wire,initial,m):
    N,A=q['N'],q['A']; names_inverse=atlas(q,m)
    m.add(occ=1,coord=2)
    locations=[q['p0']]+[names_inverse.get(y) for y in wire]
    source=[]; state=initial; states=[[initial,q['p0']]]
    for left,right in zip(locations,locations[1:]):
        if right is None: return dict(source=None,states=states)
        digit=(right+N-left-1)%N
        if digit not in range(A): return dict(source=None,states=states)
        state=(digit+state)%A; source.append(state); states.append([state,right]); m.add(coord=7,transitions=1)
    return dict(source=source,states=states)

def decode(q,m,mutant='none',cap=None):
    assert mutant=='none'
    N,A=q['N'],q['A']; names_inverse=atlas(q,m)
    m.add(coord=len(q['wire']))
    coordinates=[q['p0']]
    for y in q['wire']:
        if y not in names_inverse: return dict(query=q,valid=False,paths=[],candidates=[])
        coordinates.append(names_inverse[y])
    digits=[(v-u-1)%N for u,v in zip(coordinates,coordinates[1:])]
    if any(x>=A for x in digits): return dict(query=q,valid=False,paths=[],candidates=[])
    tab=q['dfa']
    # Independent local inverse relation compiled by forward source equations.
    key=A,tuple(map(tuple,tab))
    if key not in RELATIONS:
        relation={}
        for s in range(A):
            for a in range(A):
                b=(a-s)%A
                for state,row in enumerate(tab): relation[s,state,b]=(a,row[a]); m.add(coord=3,grammar=1)
        RELATIONS[key]=relation
    relation=RELATIONS[key]
    active=[]
    for index,entry in enumerate(q['I']):
        if cap is not None and index>=cap: break
        m.add(occ=1,coord=2)
        active.append((entry,entry[0],entry[1],[],[entry[1]]))
    for b in digits:
        nxt=[]
        for entry,s,state,word,path in active:
            a,state2=relation[s,state,b]
            nxt.append((entry,a,state2,word+[a],path+[state2])); m.add(coord=6,grammar=1,transitions=1)
        active=nxt
    paths=[]
    for entry,s,state,word,path in active:
        replay=physical(q,word,entry[0],m); inverse=recover(q,replay['wire'],entry[0],m)
        paths.append(dict(initial=entry,source=word,grammar=path,accepted=state in q['F'],replay=replay,inverse=inverse))
    return dict(query=q,valid=True,paths=paths,candidates=grouping(paths,m))

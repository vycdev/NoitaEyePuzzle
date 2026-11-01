"""A: image arrays; forward chronological reset decks."""
from itertools import permutations,combinations
from core import cells,cid,named,reset,words,observe

def path(u,v):
    q=list(u);states=[q[:]];swaps=[];t=0
    x=q.index(t);y=v.index(t)
    if x!=y:
        q[x],q[y]=q[y],q[x];swaps.append([x,y]);states.append(q[:])
    for i in range(len(q)):
        if q[i]!=v[i]:
            j=q.index(v[i]);q[i],q[j]=q[j],q[i];swaps.append([i,j]);states.append(q[:])
    return states,swaps
def prepare(ctx):
    if ctx['cap']==0:return []
    pack=[]
    for n,A,R in cells(ctx['kind']):
        ps=[list(p) for p in permutations(range(n))]
        good=[i for i,u in enumerate(ps) if u.index(R[0]) not in R]
        for z in [0,1]:pack.append({'n':n,'A':A,'R':R,'z':z,'ps':ps,'good':good})
    return pack
def graphs(pack,ctx):
    gs=[]
    for c in pack:
        n,A,R,z,ps=c['n'],c['A'],c['R'],c['z'],c['ps'];look={tuple(u):i for i,u in enumerate(ps)};good=set(c['good'])
        verts=[{'index':i,'u':named(u,z),'token':(u.index(R[0])+z)%n,'legal':i in good,'component':0 if i in good else -1} for i,u in enumerate(ps)]
        candidates=[];edges=[]
        for i,u in enumerate(ps):
            for a,b in combinations(range(n),2):
                v=u[:];v[a],v[b]=v[b],v[a];j=look[tuple(v)];ok=i in good and j in good
                candidates.append({'v':i,'swap':[(a+z)%n,(b+z)%n],'to':j,'edge':ok})
                if ok and i<j:edges.append([i,j])
        gs.append({'id':cid(n,A,z),'n':n,'A':A,'name':z,'readers':[(r+z)%n for r in R],
                   'vertices':verts,'candidates':candidates,'edges':edges,'components':[c['good']] if c['good'] else []})
    return gs
def paths(pack,ctx):
    out=[]
    for c in pack:
        n,A,z=c['n'],c['A'],c['z']
        for i in c['good']:
            ss,sw=path(c['ps'][i],c['ps'][c['good'][0]])
            out.append({'id':cid(n,A,z)+f'/v{i}','kind':'tiny','n':n,'A':A,'name':z,'readers':[(r+z)%n for r in c['R']],
                 'states':[named(s,z) for s in ss],'swaps':[[(a+z)%n,(b+z)%n] for a,b in sw],'bound':n-1})
    if ctx['kind']=='full' and ctx['cap']!=0:
        for A in [27,30]:
            for z in [0,1]:
                ss,sw=path([(i+1)%83 for i in range(83)],[(i+3)%83 for i in range(83)])
                out.append({'id':cid(83,A,z)+'/native','kind':'native','n':83,'A':A,'name':z,'readers':[(2*a+z)%83 for a in range(A)],
                 'states':[named(s,z) for s in ss],'swaps':[[(a+z)%83,(b+z)%83] for a,b in sw],'bound':82})
    return out
def menus(pack,ctx):
    out=[]
    for c in pack:
        n,A,z=c['n'],c['A'],c['z'];C=[(i+1)%n for i in range(n)]
        for i in c['good']:
            out.append({'id':cid(n,A,z)+f'/v{i}','n':n,'A':A,'name':z,'readers':[(r+z)%n for r in c['R']],
                'actions':[named(c['ps'][i],z)]+[named(C,z) for _ in range(A-1)],'reset':reset(n,z)})
    if ctx['kind']=='full' and ctx['cap']!=0:
        for A in [27,30]:
            for z in [0,1]:
                for step in [1,3]:
                    out.append({'id':cid(83,A,z)+f'/step{step}','n':83,'A':A,'name':z,'readers':[(2*a+z)%83 for a in range(A)],
                      'actions':[named([(i+step)%83 for i in range(83)],z)]+[[(i+1)%83 for i in range(83)] for _ in range(A-1)],'reset':reset(83,z)})
    return out
def one(menu,word,actual):
    n=menu['n'];deck=menu['reset'][:]
    if actual=='reset':deck=list(range(n))
    initial=deck[:];ev=[];wire=[]
    for a in word:
        u=menu['actions'][a][:]
        if actual=='identity' and a==0:u=list(range(n))
        pre=deck[:];post=[deck[u[i]] for i in range(n)]
        order='update_emit' if actual=='pre' else 'emit_update'
        label=(post if actual=='pre' else pre)[menu['readers'][a]]
        ev.append({'source':a,'read':menu['readers'][a],'action':u,'pre':pre,'post':post,'emit':label,'order':order})
        wire.append(label);deck=post
    return {'initial':initial,'events':ev,'wire':wire,'final':deck}
def physical(pack,ctx):
    rows=[]
    for m in menus(pack,ctx):
        for w in words(ctx['kind'],m['A']):
            raw=one(m,w,ctx['actual']);copy=one(m,w,ctx['actual'])
            raw.update(copy_events=copy['events'],copy_final=copy['final'])
            rows.append({'id':m['id']+'/'+(''.join(map(str,w)) or 'e'),'menu':m,'word':w,'raw':raw})
    return rows
def inverse(m,wire):
    d=m['reset'][:];decoded=[];ev=[]
    for c in wire:
        x=d.index(c);a=m['readers'].index(x) if x in m['readers'] else -1
        before=d[:]
        if a>=0:d=[d[m['actions'][a][i]] for i in range(m['n'])];decoded.append(a)
        ev.append({'label':c,'site':x,'source':a,'pre':before,'post':d[:]})
        if a<0:return None,ev,d
    return decoded,ev,d
def inverses(rows,ctx):
    out=[]
    for p in rows:
        dec,ev,final=inverse(p['menu'],p['raw']['wire'])
        src=one(p['menu'],p['word'],'law');rec=one(p['menu'],dec,'law') if dec is not None else None
        out.append({'id':p['id'],'decoded':dec,'events':ev,'final':final,
          'source_wire':src['wire'],'source_final':src['final'],'decoded_wire':rec['wire'] if rec is not None else None,
          'decoded_final':rec['final'] if rec is not None else None,'source_physics':src})
    return out
def observers(rows,invs,ctx):
    out=[]
    for p,i in zip(rows,invs):
        ref=dict(i.pop('source_physics'));ref.update(copy_events=ref['events'],copy_final=ref['final'])
        out.append({'id':p['id'],'result':observe(p['raw'],ref,i,p['word'])})
    return out

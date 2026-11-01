"""B: distinguished token and residual matching; inverse-site deck transport.

Imports no A implementation. No storage paths or other catalogue reads.
"""
from itertools import permutations
from core import cells,cid,named,reset,words,observe

def invert(u):
    x=[0]*len(u)
    for i,v in enumerate(u):x[v]=i
    return x
def image(pos):return invert(pos)
def prepare(ctx):
    if ctx['cap']==0:return []
    pack=[]
    for n,A,R in cells(ctx['kind']):
        match=[]
        for token in range(n):
            slots=[j for j in range(n) if j!=token]
            for rest in permutations(range(1,n)):
                u=[0]*n
                for j,v in zip(slots,rest):u[j]=v
                match.append((u,token))
        match.sort()
        for z in [0,1]:pack.append({'n':n,'A':A,'R':R,'z':z,'match':match})
    return pack
def graphs(pack,ctx):
    out=[]
    for c in pack:
        n,A,R,z=c['n'],c['A'],c['R'],c['z'];ms=c['match'];lookup={tuple(u):k for k,(u,t) in enumerate(ms)}
        verts=[];cs=[];es=[];members=[]
        for k,(u,t) in enumerate(ms):
            legal=t not in R
            if legal:members.append(k)
            verts.append({'index':k,'u':named(u,z),'token':(t+z)%n,'legal':legal,'component':0 if legal else -1})
            for i in range(n):
                for j in range(i+1,n):
                    # Relocate matched values at two domain sites; token position follows.
                    v=[u[q] if q!=i and q!=j else u[j] if q==i else u[i] for q in range(n)]
                    q=lookup[tuple(v)];newt=j if t==i else i if t==j else t
                    edge=legal and newt not in R
                    cs.append({'v':k,'swap':[(i+z)%n,(j+z)%n],'to':q,'edge':edge})
                    if edge and k<q:es.append([k,q])
        out.append({'id':cid(n,A,z),'n':n,'A':A,'name':z,'readers':[(r+z)%n for r in R],
                    'vertices':verts,'candidates':cs,'edges':es,'components':[members] if members else []})
    return out
def route(start,target):
    current=start[:];positions=invert(current);states=[current[:]];sw=[]
    work=[]
    if positions[0]!=target.index(0):work.append((positions[0],target.index(0)))
    def exchange(i,j):
        a,b=current[i],current[j];current[i],current[j]=b,a;positions[a],positions[b]=j,i
        sw.append([i,j]);states.append(current[:])
    for i,j in work:exchange(i,j)
    for site,want in enumerate(target):
        if current[site]!=want:exchange(site,positions[want])
    return states,sw
def paths(pack,ctx):
    out=[]
    def append(n,A,z,R,start,target,ident,kind):
        ss,sw=route(start,target)
        out.append({'id':ident,'kind':kind,'n':n,'A':A,'name':z,'readers':[(r+z)%n for r in R],
          'states':[named(s,z) for s in ss],'swaps':[[(i+z)%n,(j+z)%n] for i,j in sw],'bound':n-1})
    for c in pack:
        good=[k for k,(u,t) in enumerate(c['match']) if t not in c['R']]
        for k in good:append(c['n'],c['A'],c['z'],c['R'],c['match'][k][0],c['match'][good[0]][0],cid(c['n'],c['A'],c['z'])+f'/v{k}','tiny')
    if ctx['kind']=='full' and ctx['cap']!=0:
        for A in [27,30]:
            for z in [0,1]:append(83,A,z,list(range(0,2*A,2)),list(range(1,83))+[0],list(range(3,83))+[0,1,2],cid(83,A,z)+'/native','native')
    return out
def menus(pack,ctx):
    ms=[]
    for c in pack:
        n,A,z=c['n'],c['A'],c['z']
        for k,(u,t) in enumerate(c['match']):
            if t not in c['R']:
                ms.append({'id':cid(n,A,z)+f'/v{k}','n':n,'A':A,'name':z,'readers':[(r+z)%n for r in c['R']],
                  'actions':[named(u,z)]+[list(range(1,n))+[0] for a in range(1,A)],'reset':reset(n,z)})
    if ctx['kind']=='full' and ctx['cap']!=0:
        for A in [27,30]:
            for z in [0,1]:
                for step in [1,3]:ms.append({'id':cid(83,A,z)+f'/step{step}','n':83,'A':A,'name':z,
                  'readers':[(2*a+z)%83 for a in range(A)],'actions':[list(range(step,83))+list(range(step))]+[list(range(1,83))+[0] for a in range(1,A)],'reset':reset(83,z)})
    return ms
def one(m,w,actual):
    n=m['n'];pos=invert(m['reset']);initial=image(pos)
    if actual=='reset':pos=list(range(n));initial=image(pos)
    events=[];wire=[]
    for a in w:
        action=m['actions'][a][:]
        if actual=='identity' and a==0:action=list(range(n))
        inverse_action=invert(action);before=image(pos);newpos=[inverse_action[x] for x in pos];after=image(newpos)
        label=after[m['readers'][a]] if actual=='pre' else before[m['readers'][a]]
        events.append({'source':a,'read':m['readers'][a],'action':action,'pre':before,'post':after,'emit':label,
                       'order':'update_emit' if actual=='pre' else 'emit_update'})
        wire.append(label);pos=newpos
    return {'initial':initial,'events':events,'wire':wire,'final':image(pos)}
def physical(pack,ctx):
    out=[]
    for m in menus(pack,ctx):
        for w in words(ctx['kind'],m['A']):
            r=one(m,w,ctx['actual']);c=one(m,w,ctx['actual']);r.update(copy_events=c['events'],copy_final=c['final'])
            out.append({'id':m['id']+'/'+(''.join(str(a) for a in w) or 'e'),'menu':m,'word':w,'raw':r})
    return out
def inverses(rows,ctx):
    results=[]
    for r in rows:
        m=r['menu'];pos=invert(m['reset']);source=[];events=[];valid=True
        for label in r['raw']['wire']:
            site=pos[label];mapping={x:a for a,x in enumerate(m['readers'])};a=mapping.get(site,-1);before=image(pos)
            if a>=0:
                uinv=invert(m['actions'][a]);pos=[uinv[x] for x in pos];source.append(a)
            events.append({'label':label,'site':site,'source':a,'pre':before,'post':image(pos)})
            if a<0:valid=False;break
        dec=source if valid else None;sr=one(m,r['word'],'law');dr=one(m,dec,'law') if valid else None
        results.append({'id':r['id'],'decoded':dec,'events':events,'final':image(pos),
          'source_wire':sr['wire'],'source_final':sr['final'],'decoded_wire':dr['wire'] if valid else None,'decoded_final':dr['final'] if valid else None,'source_physics':sr})
    return results
def observers(rows,invs,ctx):
    out=[]
    for r,i in zip(rows,invs):
        ref=dict(i.pop('source_physics'));ref.update(copy_events=ref['events'],copy_final=ref['final'])
        out.append({'id':r['id'],'result':observe(r['raw'],ref,i,r['word'])})
    return out

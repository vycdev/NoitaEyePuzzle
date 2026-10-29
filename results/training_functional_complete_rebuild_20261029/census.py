"""Step 246 census; factorization and menu ordering informed by step 207."""
import itertools,math,random
from collections import deque
from primitives import action,reverse_dependencies,prefix_dependencies,alternatives
from validators import scatter,validate_component,verify_packet

def factorize(key,m):
    n=len(key['D']); S=tuple(key['S'])
    if key['pairs'] is not None:
        rows=[[tuple(sorted(p)) for p in row] for row in key['pairs']]
    else:
        inverse=[0]*n
        for i,x in enumerate(S): inverse[x]=i
        rows=[]
        for u in key['U']:
            target=[inverse[x] for x in u]; row=list(range(n)); pairs=[]
            for i,x in enumerate(target):
                if row[i]!=x:
                    j=row.index(x); row[i],row[j]=row[j],row[i]; pairs.append(tuple(sorted((i,j))))
            assert row==target and len(pairs)<=m and (m-len(pairs))%2==0
            while len(pairs)<m: pairs.extend([(0,1),(0,1)])
            rows.append(pairs)
    assert all(len(row)==m and action(S,row)==tuple(key['U'][a]) for a,row in enumerate(rows))
    return rows

def certificate(readers,actions,choices):
    parent={r:None for r in readers}; todo=deque(parent)
    while todo:
        p=todo.popleft()
        for a,u in enumerate(actions):
            if len(choices[a])!=1: continue
            q=u[p]
            if q not in parent: parent[q]=(p,a); todo.append(q)
    return parent

def compute(item,index):
    p=item['packet']; k=item['key']; n=p['N']; D=tuple(k['D']); r=tuple(k['r']); U=list(map(tuple,k['U'])); S=tuple(k['S']); fs=factorize(k,p['m']); bodies=[b['pt'] for b in p['known']]
    for a,u in enumerate(U): assert validate_component(S,fs[a],u,r,r[a])
    I,Q=reverse_dependencies(bodies,r,U); assert (I,Q)==prefix_dependencies(bodies,r,U)
    details=[]; opts=[]; recipes=[]
    for a in range(len(U)):
        layers,free,j,found=alternatives(S,fs[a],Q[a],r[a],r)
        assert all(len(rec)==p['m'] and validate_component(S,rec,u,r,r[a]) and all(u[x]==U[a][x] for x in Q[a]) for u,rec in found.items())
        opts.append(list(found)); recipes.append(found)
        details.append({'action_query_sites':sorted(Q[a]),'layer_query_sites':[sorted(x) for x in layers], 'free_layers':free,'selected_layer':j,'selected_layer_unqueried_sites':sorted(set(range(n))-layers[j]) if j is not None else [],'actions':[{'action':list(u),'transcript':[list(x) for x in rec]} for u,rec in found.items()]})
    count=math.factorial(n-len(I))*math.prod(map(len,opts)); parents=certificate(r,U,opts)
    unused=sorted(set(range(n))-I); menu=[(D,U)]; desc=[{'kind':'base'}]
    if len(unused)>=2:
        d=list(D); x,y=unused[:2]; d[x],d[y]=d[y],d[x]; menu.append((tuple(d),U)); desc.append({'kind':'initial_deck','sites':[x,y]})
    pools=[[u for u in opts[a] if u!=U[a]] for a in range(len(U))]; indices=[0]*len(U)
    while len(menu)<129:
        changed=False
        for a,pool in enumerate(pools):
            i=indices[a]
            if i<len(pool) and len(menu)<129:
                indices[a]+=1;changed=True; v=U.copy();v[a]=pool[i];j=details[a]['selected_layer']; pair=recipes[a][pool[i]][j]
                menu.append((D,v));desc.append({'kind':'layer','letter':a,'layer':j,'pair':list(pair),'rank':i})
        if not changed:break
    extreme=[pool[-1] if pool else U[a] for a,pool in enumerate(pools)]
    d=list(D)
    for x,y in zip(unused,reversed(unused)):
        if x>=y: break
        d[x],d[y]=d[y],d[x]
    extra=[(tuple(d),extreme)]; rng=random.Random(246000000+index)
    for _ in range(16):
        d=list(D); values=[d[x] for x in unused];rng.shuffle(values)
        for x,y in zip(unused,values): d[x]=y
        extra.append((tuple(d),[rng.choice(c) for c in opts]))
    allkeys=menu+extra
    certificate_ok,physical,full=verify_packet(n,I,opts,r,U,parents,count,D,bodies,allkeys)
    assert certificate_ok and physical
    for d,us in allkeys:
        for b in p['known']: assert scatter(d,us,r,b['pt'])==tuple(b['ct'])
    return {'id':p['id'],'bodies':len(bodies),'initial_query_sites':sorted(I),'initial_deck_count':str(math.factorial(n-len(I))),'query_visits':sum(len(b)*(len(b)-1)//2 for b in bodies),'letters':details,'count':str(count),'common_letters':[a for a,c in enumerate(opts) if len(c)==1], 'closure':[{'site':site,'parent':None if parent is None else parent[0], 'letter':None if parent is None else parent[1]} for site,parent in sorted(parents.items())], 'menu':desc,'random_namespace':246000000+index,'physical_members':len(allkeys),'physical_bodies':len(allkeys)*len(bodies),'physical_characters':len(allkeys)*sum(map(len,bodies)), 'status':'PASS' if full else 'UNKNOWN'}

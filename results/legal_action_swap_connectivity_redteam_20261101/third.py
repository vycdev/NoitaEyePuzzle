"""C: recursively assigned inverse matchings, BFS, dictionary physics/inversion.

No A/B imports. Literal protocol repeated deliberately. Checks entire parsed tree.
"""
from collections import deque
from core import same,visit

def lift(u,z):
    d={((s+z)%len(u)):((v+z)%len(u)) for s,v in enumerate(u)}
    return [d[s] for s in range(len(u))]
def inversion_matchings(n):
    images=[]
    def assign(value,remaining,where):
        if value==n:
            u=[None]*n
            for v,s in enumerate(where):u[s]=v
            images.append(u);return
        for s in remaining:assign(value+1,[q for q in remaining if q!=s],where+[s])
    assign(0,list(range(n)),[])
    return sorted(images)
def recipes(kind):
    if kind=='full':return [(3,2,[0,2]),(4,2,[0,2]),(5,2,[0,2]),(6,2,[0,2])]
    if kind in ['mini','epsilon']:return [(3,2,[0,2])]
    if kind=='N1':return [(1,1,[0])]
    if kind=='singleton':return [(2,1,[0])]
    if kind=='fullread':return [(3,3,[0,1,2])]
    if kind=='zero':return []
    raise AssertionError('unknown domain')
def ident(n,A,z):return 'n'+str(n)+'a'+str(A)+'z'+str(z)
def cpath(u,target):
    q=dict(enumerate(u));dest={v:i for i,v in enumerate(target)};states=[u[:]];swaps=[]
    token=next(i for i in q if q[i]==0);end=dest[0]
    def swap(i,j):
        q[i],q[j]=q[j],q[i];swaps.append([i,j]);states.append([q[k] for k in range(len(u))])
    if token!=end:swap(token,end)
    while any(q[i]!=target[i] for i in q):
        i=min(i for i in q if q[i]!=target[i]);j=next(k for k in q if q[k]==target[i]);swap(i,j)
    return states,swaps
def base_menu(n,A,R,z,u,label):
    original=[u]+[[(j+1)%n for j in range(n)] for a in range(1,A)]
    return {'id':ident(n,A,z)+label,'n':n,'A':A,'name':z,'readers':[(r+z)%n for r in R],
       'actions':[lift(x,z) for x in original],'reset':lift(list(reversed(range(n))),z)}
def catalogue(ctx):
    if ctx['cap']==0:return [],[],[]
    graphs=[];paths=[];menus=[]
    for n,A,R in recipes(ctx['kind']):
        ims=inversion_matchings(n);index={tuple(v):j for j,v in enumerate(ims)}
        allowed=[j for j,v in enumerate(ims) if next(s for s in range(n) if v[s]==R[0]) not in R]
        aset=set(allowed)
        for z in [0,1]:
            vertices=[];cs=[];edges=[];adj={j:[] for j in allowed}
            for j,u in enumerate(ims):
                token=u.index(R[0]);legal=j in aset
                vertices.append({'index':j,'u':lift(u,z),'token':(token+z)%n,'legal':legal,'component':0 if legal else -1})
                for s in range(n):
                    for t in range(s+1,n):
                        v=[u[k] for k in range(n)];v[s]=u[t];v[t]=u[s];k=index[tuple(v)]
                        ok=j in aset and k in aset
                        cs.append({'v':j,'swap':[(s+z)%n,(t+z)%n],'to':k,'edge':ok})
                        if ok:
                            assert sum(u[l]!=v[l] for l in range(n))==2
                            adj[j].append(k)
                            if j<k:edges.append([j,k])
            components=[];seen=set()
            for j in allowed:
                if j in seen:continue
                todo=deque([j]);members=[];seen.add(j)
                while todo:
                    x=todo.popleft();members.append(x)
                    for y in adj[x]:
                        if y not in seen:seen.add(y);todo.append(y)
                components.append(sorted(members))
            assert components==([allowed] if allowed else [])
            assert len(allowed)==(n-A)*__import__('math').factorial(n-1)
            assert all(len(adj[j])==n*(n-1)//2-A for j in allowed)
            graphs.append({'id':ident(n,A,z),'n':n,'A':A,'name':z,'readers':[(r+z)%n for r in R],
              'vertices':vertices,'candidates':cs,'edges':edges,'components':components})
            for j in allowed:
                ss,sw=cpath(ims[j],ims[allowed[0]])
                paths.append({'id':ident(n,A,z)+f'/v{j}','kind':'tiny','n':n,'A':A,'name':z,
                  'readers':[(r+z)%n for r in R],'states':[lift(s,z) for s in ss],
                  'swaps':[[(x+z)%n,(y+z)%n] for x,y in sw],'bound':n-1})
                menus.append(base_menu(n,A,R,z,ims[j],f'/v{j}'))
    if ctx['kind']=='full':
        for A in [27,30]:
            for z in [0,1]:
                u=[(j+1)%83 for j in range(83)];v=[(j+3)%83 for j in range(83)];R=[2*a for a in range(A)]
                ss,sw=cpath(u,v)
                paths.append({'id':ident(83,A,z)+'/native','kind':'native','n':83,'A':A,'name':z,
                    'readers':[(r+z)%83 for r in R],'states':[lift(s,z) for s in ss],
                    'swaps':[[(x+z)%83,(y+z)%83] for x,y in sw],'bound':82})
                for step,end in [(1,u),(3,v)]:menus.append(base_menu(83,A,R,z,end,f'/step{step}'))
    for p in paths:
        n=p['n'];R=p['readers'];t=R[0];ss=p['states'];sw=p['swaps']
        assert len(sw)<=p['bound']==n-1 and len(ss)==len(sw)+1
        for u in ss:assert sorted(u)==list(range(n)) and u.index(t) not in R
        for u,v,(s,t) in zip(ss,ss[1:],sw):
            assert s!=t and all(v[k]==(u[t] if k==s else u[s] if k==t else u[k]) for k in range(n))
    for m in menus:
        # FULL bank, including all native actions/readers, not only0/1.
        assert len(set(m['readers']))==m['A']
        assert sorted(m['reset'])==list(range(m['n']))
        for a,u in enumerate(m['actions']):
            assert sorted(u)==list(range(m['n']))
            assert u.index(m['readers'][a]) not in m['readers']
    return graphs,paths,menus

def physical(m,word,actual):
    n=m['n'];D={s:l for s,l in enumerate(m['reset'])}
    if actual=='reset':D={s:s for s in range(n)}
    initial=[D[s] for s in range(n)];events=[];wire=[]
    for a in word:
        U={s:l for s,l in enumerate(m['actions'][a])}
        if actual=='identity' and a==0:U={s:s for s in range(n)}
        before=[D[s] for s in range(n)];after={s:D[U[s]] for s in range(n)}
        c=after[m['readers'][a]] if actual=='pre' else D[m['readers'][a]]
        events.append({'source':a,'read':m['readers'][a],'action':[U[s] for s in range(n)],'pre':before,
          'post':[after[s] for s in range(n)],'emit':c,'order':'update_emit' if actual=='pre' else 'emit_update'})
        wire.append(c);D=after
        assert len(set(D.values()))==n
    return {'initial':initial,'events':events,'wire':wire,'final':[D[s] for s in range(n)]}
def complete_physics(m,w,actual):
    p=physical(m,w,actual);independent=physical(m,w,actual)
    p['copy_events']=independent['events'];p['copy_final']=independent['final']
    return p
def invert_and_replay(m,w,raw):
    D=dict(enumerate(m['reset']));out=[];events=[];valid=True
    for c in raw['wire']:
        site=next(s for s,l in D.items() if l==c);a=next((a for a,s in enumerate(m['readers']) if s==site),-1)
        before=[D[s] for s in range(m['n'])]
        if a!=-1:
            D={s:D[t] for s,t in enumerate(m['actions'][a])};out.append(a)
        events.append({'label':c,'site':site,'source':a,'pre':before,'post':[D[s] for s in range(m['n'])]})
        if a==-1:valid=False;break
    decoded=out if valid else None;source=physical(m,w,'law');recovered=physical(m,out,'law') if valid else None
    return {'decoded':decoded,'events':events,'final':[D[s] for s in range(m['n'])],
     'source_wire':source['wire'],'source_final':source['final'],
     'decoded_wire':recovered['wire'] if valid else None,'decoded_final':recovered['final'] if valid else None,'source_physics':source}
def observer(raw,original,inv,w):
    result={'rule_errors':0,'emission_errors':0,'state_errors':0}
    for x,y in zip(raw['events'],original['events']):
        result['rule_errors']+=int(x['action']!=y['action'] or x['order']!=y['order'])
        result['emission_errors']+=int(x['emit']!=y['emit'])
        result['state_errors']+=int(x['pre']!=y['pre'] or x['post']!=y['post'])
    result.update(terminal_error=raw['final']!=original['final'],reset_error=raw['initial']!=original['initial'],
      copy_ok=raw['events']==raw['copy_events'] and raw['final']==raw['copy_final'],source_ok=inv['decoded']==w,
      source_replay_ok=raw['wire']==inv['source_wire'],decoded_replay_ok=raw['wire']==inv['decoded_wire'],
      doubles=sum(raw['wire'][j]==raw['wire'][j-1] for j in range(1,len(raw['wire']))),unchanged=raw==original)
    return result
def csummary(g,p,f,i,o,d,status):
    s={k:0 for k in ['vertices','legal','rejected','candidates','edges','components','paths','rows','events','epsilon',
      'bad_rows','unchanged_rows','source_failures','replay_failures','terminal_errors','rule_errors','emission_errors','doubles']}
    for x in g:
        s['vertices']+=len(x['vertices']);s['legal']+=sum(v['legal'] for v in x['vertices']);s['rejected']+=sum(not v['legal'] for v in x['vertices'])
        s['candidates']+=len(x['candidates']);s['edges']+=len(x['edges']);s['components']+=len(x['components'])
    s['paths']=len(p);s['rows']=len(f);s['events']=sum(len(x['raw']['events']) for x in f);s['epsilon']=sum(x['word']==[] for x in f)
    for x,y in zip(o,d):
        v=x['result'];s['bad_rows']+=int(y['verdict']=='FAIL');s['unchanged_rows']+=int(v['unchanged'])
        s['source_failures']+=int(not v['source_ok']);s['replay_failures']+=int(not v['source_replay_ok'])
        for key,field in [('terminal_errors','terminal_error'),('rule_errors','rule_errors'),('emission_errors','emission_errors'),('doubles','doubles')]:s[key]+=int(v[field])
    s['status']=status;s['verdict']='INCOMPLETE' if status=='INCOMPLETE' else ('FAIL' if s['bad_rows'] else 'PASS')
    return s
def consume(report,ctx):
    assert ctx['schema']=='LASC-RT1' and ctx['actual'] in ['law','identity','pre','reset']
    assert ctx['cap'] in [None,0] and ctx['status']==('INCOMPLETE' if ctx['cap']==0 else 'COMPLETE')
    assert type(report) is dict and set(report)==set(['metadata','graph','path','physical','inverse','observer','decision','summary','witness'])
    if ctx['cap']==0:
        # Explicit zero-constructor INCOMPLETE branch; no catalogue call.
        g=[];p=[];menus=[];branch='INCOMPLETE_CAP0'
    else:
        g,p,menus=catalogue(ctx);branch='REGULAR' if menus else ('EMPTY_DOMAIN' if ctx['kind']=='zero' else 'EMPTY_LEGAL_GRAPH')
    assert same(report['graph'],g),'graph/candidate/component mismatch'
    assert same(report['path'],p),'path/endpoint mismatch'
    phys=[];invs=[];obs=[];dec=[]
    wordbank=[[],[0],[1],[0,0],[0,1],[1,0],[1,1]]
    for m in menus:
        ws=[[]] if ctx['kind']=='epsilon' else [w for w in wordbank if all(a<m['A'] for a in w)]
        for w in ws:
            rowid=m['id']+'/'+(''.join(str(a) for a in w) or 'e')
            raw=complete_physics(m,w,ctx['actual'])
            inv=invert_and_replay(m,w,raw);inv['id']=rowid
            original=dict(inv.pop('source_physics'));original.update(copy_events=original['events'],copy_final=original['final'])
            o=observer(raw,original,inv,w)
            verdict='PASS' if o['unchanged'] and o['source_ok'] and o['source_replay_ok'] and o['decoded_replay_ok'] and o['copy_ok'] and not o['doubles'] else 'FAIL'
            phys.append({'id':rowid,'menu':m,'word':w,'raw':raw});invs.append(inv);obs.append({'id':rowid,'result':o});dec.append({'id':rowid,'verdict':verdict})
    for key,expected in [('physical',phys),('inverse',invs),('observer',obs),('decision',dec)]:assert same(report[key],expected),key+' mismatch'
    meta=dict(ctx,constructed={'graphs':len(g),'paths':len(p),'rows':len(phys)})
    assert same(report['metadata'],meta),'metadata/completion mismatch'
    s=csummary(g,p,phys,invs,obs,dec,ctx['status'])
    assert same(report['summary'],s),'summary/verdict mismatch'
    cw={'bad_rows':[d['id'] for d in dec if d['verdict']=='FAIL'],
        'unchanged_rows':[o['id'] for o in obs if o['result']['unchanged']],
        'epsilon_rows':[r['id'] for r in phys if not r['word']],
        'rejected_vertices':[[x['id'],v['index']] for x in g for v in x['vertices'] if not v['legal']],
        'path_endpoints':[[x['id'],x['states'][0],x['states'][-1]] for x in p]}
    assert same(report['witness'],cw),'witness mismatch'
    return {'schema':'C-RT1','branch':branch,'verdict':s['verdict'],'summary':s,
        'checked':{'vertices':s['vertices'],'candidates':s['candidates'],'paths':len(p),'rows':len(phys),'field_groups':9},
        'constructor_calls':0 if ctx['cap']==0 else 1,'entire_tree':True}

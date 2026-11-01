"""Primary route. No historical scientific imports. CLI is in entry.py."""
import hashlib, itertools, json
from collections import deque

def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True)+'\n'

def words(k,n):
    for length in range(n+1):
        for w in itertools.product(range(k),repeat=length):
            yield ''.join(map(str,w))

def tables():
    out=[]
    for m in [(2,2),(2,3),(3,2),(3,3)]:
        for law in ['RL','PC']:
            states=([[-1,-1]]+[[a,j] for a in range(2) for j in range(m[a])]
                    if law=='RL' else [list(s) for s in itertools.product(*[range(z) for z in m])])
            tt=[];ee=[]
            for s in states:
                t=[];e=[]
                for a in range(2):
                    if law=='RL':
                        j=(s[1]+1)%m[a] if s[0]==a else 0
                        ns=[a,j]
                    else:
                        j=s[a];ns=s.copy();ns[a]=(j+1)%m[a]
                    t.append(states.index(ns));e.append((m[0] if a else 0)+j)
                tt.append(t);ee.append(e)
            out.append(dict(id=f'{law}{m[0]}{m[1]}',law=law,pools=list(m),states=states,
                            alphabet=2,reset=0,T=tt,E=ee))
    for law in ['P','ER']:
        states=[[q,p] for q in range(3) for p in range(2)];tt=[];ee=[]
        for q,p in states:
            tr=[];em=[]
            for a in range(3):
                em.append(2*(3*p+a)+int(q==2 and a==0))
                z=0 if law=='ER' else ((0,2,1)[q] if a<2 else (1,0,2)[q])
                tr.append(states.index([z,1-p]))
            tt.append(tr);ee.append(em)
        out.append(dict(id=law,law=law,states=states,alphabet=3,reset=0,T=tt,E=ee))
    for t in itertools.product(range(2),repeat=4):
        for e in itertools.product(range(2),repeat=4):
            out.append(dict(id='S'+''.join(map(str,t))+''.join(map(str,e)),law='stress',
                            states=[0,1],alphabet=2,reset=0,
                            T=[list(t[:2]),list(t[2:])],E=[list(e[:2]),list(e[2:])]))
    return out

def grammar(k,alt=False):
    return dict(start=0,accept=[0,1],T=[[1,2,2],[2,0,2],[2,2,2]]) if alt else dict(start=0,accept=[0],T=[[0]*k])

def reachable(m):
    paths={m['reset']:''};q=deque(paths)
    while q:
        s=q.popleft()
        for a,t in enumerate(m['T'][s]):
            if t not in paths:paths[t]=paths[s]+str(a);q.append(t)
    return sorted(paths),[[s,paths[s]] for s in sorted(paths)]

def refine(m,domain):
    c={s:0 for s in domain}
    while True:
        sig={s:(tuple(m['E'][s]),tuple(c[t] for t in m['T'][s])) for s in domain}
        order={z:i for i,z in enumerate(sorted(set(sig.values())))}
        d={s:order[sig[s]] for s in domain}
        if all((c[s]==c[t])==(d[s]==d[t]) for s in domain for t in domain):return d
        c=d

def distinguish(m,s,t,g,start=0):
    # Track output mismatch through a DFA; acceptance, not a fixed depth, stops BFS.
    queue=deque([(s,t,start,False,'')]);seen={(s,t,start,False)}
    while queue:
        u,v,z,b,w=queue.popleft()
        if b and z in g['accept']:return w
        for a in range(m['alphabet']):
            zz=g['T'][z][a];bb=b or m['E'][u][a]!=m['E'][v][a]
            nxt=(m['T'][u][a],m['T'][v][a],zz,bb)
            if nxt not in seen:seen.add(nxt);queue.append((*nxt,w+str(a)))
    return None

def merge(m,s,t,g,eq):
    if eq[s,t,g['start']]:return None
    queue=deque([(s,t,g['start'],'')]);seen={(s,t,g['start'])}
    while queue:
        u,v,z,w=queue.popleft()
        if w and z in g['accept'] and eq[u,v,z]:return w
        for a in range(m['alphabet']):
            nxt=m['T'][u][a],m['T'][v][a],g['T'][z][a]
            if nxt not in seen:seen.add(nxt);queue.append((*nxt,w+str(a)))
    return None

def panel(m,domain,g,universal):
    ds={(s,t,z):distinguish(m,s,t,g,z) for s in domain for t in domain for z in range(len(g['T']))}
    eq={k:v is None for k,v in ds.items()}
    if universal:
        c=refine(m,domain)
        assert all(eq[s,t,0]==(c[s]==c[t]) for s in domain for t in domain)
    rows=[[s,t,ds[s,t,g['start']],merge(m,s,t,g,eq)] for s in domain for t in domain]
    classes=[]
    for s in domain:
        if not any(s in c for c in classes):classes.append([t for t in domain if eq[s,t,g['start']]])
    # Relative equivalence at a fixed grammar origin is an equivalence, not necessarily a congruence.
    return dict(domain=domain,grammar=g,classes=classes,rows=rows)

def execute(m,s,w):
    y=[]
    for c in w:
        a=int(c);y.append(m['E'][s][a]);s=m['T'][s][a]
    return y,s

def physical(m,s,w):
    """Independent arithmetic/run-history evaluator for named supplied-key models."""
    if m['law']=='stress':return execute(m,s,w)
    state=m['states'][s];y=[]
    if m['law'] in ('RL','PC'):
        m0,m1=m['pools'];sizes=[m0,m1]
        for i,ch in enumerate(w):
            a=int(ch)
            if m['law']=='PC':
                j=(state[a]+w[:i].count(ch))%sizes[a]
            else:
                r=0
                for old in reversed(w[:i]):
                    if old!=ch:break
                    r+=1
                j=(state[1]+r+1)%sizes[a] if r==i and state[0]==a else r%sizes[a]
            y.append((m0 if a else 0)+j)
        if not w:return [],s
        if m['law']=='PC':last=[(state[a]+w.count(str(a)))%sizes[a] for a in range(2)]
        else:last=[int(w[-1]),y[-1]-(m0 if w[-1]=='1' else 0)]
    else:
        q,p=state
        for ch in w:
            a=int(ch);y.append(6*p+2*a+(1 if q==2 and a==0 else 0));p^=1
            if m['law']=='ER':q=0
            elif a==2:q=1-q if q<2 else q
            elif q:q=3-q
        last=[q,p]
    return y,m['states'].index(last)

def decode(m,y):
    if m['law'] in ('RL','PC'):
        w=''.join('0' if v<m['pools'][0] else '1' for v in y)
    else:w=''.join(str((v//2)%3) for v in y)
    assert physical(m,m['reset'],w)[0]==y
    return w

def audit(m):
    h=hashlib.sha256();count=symbols=roundtrips=0
    for s in range(len(m['states'])):
        for w in words(m['alphabet'],3 if m['law']=='stress' else 5):
            y,t=execute(m,s,w)
            assert (y,t)==physical(m,s,w)
            h.update(canon([s,w,y,t]).encode());count+=1;symbols+=len(w)
            if m['law']!='stress':
                assert all(a!=b for a,b in zip(y,y[1:]))
                if s==m['reset']:assert decode(m,y)==w;roundtrips+=1
    return dict(traces=count,symbols=symbols,roundtrips=roundtrips,sha256=h.hexdigest())

def packets(ms):
    by={m['id']:m for m in ms};out=[]
    for sizes in ['22','23','32','33']:
        for f,z in [('00','0101'),('11','1010'),('01','0011')]:
            w='01'+f+'0011'+z;ys=[]
            for law in ['RL','PC']:
                m=by[law+sizes];y,t=execute(m,0,w);assert decode(m,y)==w
                ys.append(y)
            assert all(len(set(y[4:8]))==4 for y in ys)
            out.append(dict(arms=['RL'+sizes,'PC'+sizes],source=w,reset=0,opening='01',block=[4,8],outputs=ys))
    for h in ['00','02']:
        for z in ['01','00']:
            w=h+'0101'+z;ys=[]
            for law in ['P','ER']:
                m=by[law];y,t=execute(m,0,w);assert decode(m,y)==w;ys.append(y)
            assert ys[0][2:6]==ys[1][2:6]
            out.append(dict(arms=['P','ER'],source=w,reset=0,opening='0',block=[2,6],outputs=ys))
    return out

def primary():
    ms=tables();cases=[]
    for m in ms:
        r,h=reachable(m);n=len(m['states']);k=m['alphabet']
        panels={}
        for tag,d in [('full',list(range(n))),('reachable',r)]:
            panels['universal_'+tag]=panel(m,d,grammar(k),True)
            if m['law'] in ('P','ER'):panels['alt_'+tag]=panel(m,d,grammar(k,True),False)
        perm=all(len({m['T'][s][a] for s in range(n)})==n for a in range(k))
        cases.append(dict(table=m,reachable=r,histories=h,permutation=perm,panels=panels,audit=audit(m)))
    return dict(schema='OE815-v1',status='EXACT',cases=cases,packets=packets(ms))

def summary(o):
    cases=o['cases'];rows=[]
    for c in cases:
        p=c['panels']['universal_full'];r=c['panels']['universal_reachable']
        rows.append([c['table']['id'],len(c['table']['states']),len(c['reachable']),len(p['classes']),len(r['classes']),sum(x[3] is not None for x in p['rows']),sum(x[3] is not None for x in r['rows']),c['permutation']])
    return dict(status=o['status'],label='REPLICATION_COMPLETE' if o['status']=='EXACT' else 'INPUT_LIMITED',
                object_sha256=hashlib.sha256(canon(o).encode()).hexdigest(),
                cases=len(cases),states=sum(r[1] for r in rows),reachable_states=sum(r[2] for r in rows),
                pairs=sum(len(p['rows']) for c in cases for p in c['panels'].values()),
                universal_full_pairs=sum(len(c['panels']['universal_full']['rows']) for c in cases),
                universal_reachable_pairs=sum(len(c['panels']['universal_reachable']['rows']) for c in cases),
                traces=sum(c['audit']['traces'] for c in cases),symbols=sum(c['audit']['symbols'] for c in cases),
                roundtrips=sum(c['audit']['roundtrips'] for c in cases),comparisons=len(o['packets']),packets=2*len(o['packets']),rows=rows)

def render(d):
    return '# Observable erasure independent report\n\nDecision: '+d['label']+'\n\n'+canon(d)+'\n|Machine|States|Reachable|Full residuals|Reach residuals|Full mergers|Reach mergers|Permutation|\n|---|---:|---:|---:|---:|---:|---:|---|\n'+''.join('|'+ '|'.join(str(v) for v in row)+'|\n' for row in d['rows'])

def parse(text):
    lines=text.splitlines();label=next(x[10:] for x in lines if x.startswith('Decision: '))
    d=json.loads(next(x for x in lines if x.startswith('{')))
    assert label==d['label']
    rows=[x.strip('|').split('|') for x in lines if x.startswith('|')][2:]
    assert rows==[[str(x) for x in row] for row in d['rows']]
    assert text==render(d)
    return d

def write_run(path,o):
    path.mkdir(parents=True,exist_ok=False)
    d=summary(o)
    (path/'OBJECT.json').write_text(canon(o));(path/'DECISION.json').write_text(canon(d));(path/'REPORT.md').write_text(render(d))
    seal={f:dict(bytes=(path/f).stat().st_size,sha256=hashlib.sha256((path/f).read_bytes()).hexdigest()) for f in ['OBJECT.json','DECISION.json','REPORT.md']}
    (path/'SEALED.json').write_text(canon(seal));return seal

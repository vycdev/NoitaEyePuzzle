"""Route B: independently built tables, forward pair-language exhaustion.

Does not import primary. All equality and negative certificates are determined
by exhaustive path reachability rather than partition refinement.
"""
import json
from pathlib import Path
D=Path(__file__).resolve().parent

def cases(profile):
    refs=json.loads((D/'REFERENCES.json').read_text())
    ms=[]
    for number in range(256):
        if profile!='main' and number not in range(0,256,17): continue
        tcode,ecode=divmod(number,16)
        T=[[((tcode>>(3-2*s-a))&1) for a in range(2)] for s in range(2)]
        E=[[((ecode>>(3-2*s-a))&1) for a in range(2)] for s in range(2)]
        ms.append({'id':f'S{number:03}', 'T':T, 'E':E, 'reset':0})
    for machine in ms+refs:
        k=len(machine['T'][0]); gs=[]
        if machine['id'][0]=='S':
            for number in range(81):
                digits=[(number//(3**j))%3-1 for j in (3,2,1,0)]
                gs.append((f'G{number:02}',[digits[:2],digits[2:]]))
        else:
            gs=[('ANY',[[0 for _ in range(k)]]),('ALT',[[1 if a==0 else -1 for a in range(k)],[0 if a==1 else -1 for a in range(k)]])]
        for name,gram in gs: yield machine,name,gram

def transitions(T,E,G):
    n=len(T); out=[]
    for v in range(len(G)*n*n):
        g,st=divmod(v,n*n); s,t=divmod(st,n); edges=[]
        for a in range(len(G[g])):
            h=G[g][a]
            if h!=-1: edges.append([a,h*n*n+n*T[s][a]+T[t][a],int(E[s][a]!=E[t][a])])
        out.append(edges)
    return out

def explore(edges,start,goal=None,silent=False):
    # Level-order list traversal; retain exact words and all visited vertices.
    todo=[(start,())]; reached={start}; head=0
    while head<len(todo):
        node,prefix=todo[head]; head+=1
        for a,nxt,unequal in edges[node]:
            word=prefix+(a,)
            if goal is None and unequal: return {'w':list(word)}
            if silent and unequal: continue
            if goal is not None and nxt in goal: return {'w':list(word)}
            if nxt not in reached: reached.add(nxt); todo.append((nxt,word))
    return {'closed':sorted(reached)}

def reset_paths(T,G,start):
    paths={(0,start):[]}; todo=[(0,start)]
    for g,s in todo:
        for a in range(len(G[g])):
            if G[g][a]==-1: continue
            p=(G[g][a],T[s][a])
            if p not in paths: paths[p]=paths[g,s]+[a]; todo.append(p)
    return paths

def pad_symbols(G,g):
    reachable={g}
    while True:
        more=reachable|{h for r in reachable for h in G[r] if h!=-1}
        if more==reachable: break
        reachable=more
    ans=[]
    for a in range(len(G[0])):
        if any(G[r][a]==-1 for r in reachable): continue
        # After m steps every unary path is on a cycle. Check a full period
        # window of m steps for each origin; no cycle-decomposition code shared.
        valid=True
        for r in reachable:
            v=r
            for _ in range(len(G)): v=G[v][a]
            for _ in range(len(G)):
                if any(h==-1 for h in G[v]): valid=False
                v=G[v][a]
        if valid: ans.append(a)
    return ans

def physical(T,E,G,s,g,word):
    out=[]
    for a in word:
        assert G[g][a]!=-1, 'forbidden-edge admission'
        out.append(E[s][a]); s=T[s][a]; g=G[g][a]
    return s,g,out

def audit(obj):
    T,E,G=obj['T'],obj['E'],obj['G']; n=len(T); adj=obj['graph']; ua=obj['ugraph']
    checks=symbols=0
    for row in obj['rows']:
        s,t,g=row['s'],row['t'],row['g']; root=(g*n+s)*n+t
        assert row['joint']==all(h is not None for h in row['h'])
        for state,history in zip((s,t),row['h']):
            if history is not None:
                ss,gg,_=physical(T,E,G,obj['reset'],0,history)
                assert (ss,gg)==(state,g); checks+=1; symbols+=len(history)
        for field in ('ud','d','m','sm','um'):
            cert=row[field]
            if 'na' in cert: continue
            universal=field=='ud'; grammar=[[0]*len(T[0])] if universal else G
            origin=0 if universal else g
            if 'w' in cert:
                word=cert['w']; assert word
                ss,gg,ox=physical(T,E,grammar,s,origin,word)
                tt,hh,oy=physical(T,E,grammar,t,origin,word)
                assert gg==hh
                if field in ('ud','d'): assert ox!=oy
                else:
                    target=obj['rows'][(gg*n+ss)*n+tt]
                    assert target['u' if field=='um' else 'r']
                    if field=='sm': assert ox==oy
                checks+=2; symbols+=2*len(word)
            else:
                edges=ua if universal else adj
                rr=s*n+t if universal else root
                closed=set(cert['closed']); assert rr in closed
                for v in closed:
                    for _,w,diff in edges[v]:
                        if field in ('ud','d'): assert not diff
                        if field=='sm' and diff: continue
                        assert w in closed
                        if field in ('m','sm','um'):
                            assert not obj['rows'][w]['u' if field=='um' else 'r']
    return checks,symbols

def build(machine,name,G):
    T,E=machine['T'],machine['E']; n=len(T); m=len(G)
    edges=transitions(T,E,G); univ=transitions(T,E,[[0]*len(T[0])])
    uc=[explore(univ,i) for i in range(n*n)]; rc=[explore(edges,i) for i in range(m*n*n)]
    uq={i for i,c in enumerate(uc) if 'closed' in c}; rq={i for i,c in enumerate(rc) if 'closed' in c}
    utarget={i for i in range(len(edges)) if i%(n*n) in uq}
    paths=reset_paths(T,G,machine['reset']); rows=[]
    for i in range(len(edges)):
        g,st=divmod(i,n*n); s,t=divmod(st,n)
        rows.append({'g':g,'s':s,'t':t,'u':st in uq,'r':i in rq,'ud':uc[st],'d':rc[i],
            'h':[paths.get((g,s)),paths.get((g,t))], 'joint':(g,s) in paths and (g,t) in paths,
            'g_reachable':g in {p[0] for p in paths},'nonempty':sum(h!=-1 for h in G[g])>0,
            'm':{'na':True} if i in rq else explore(edges,i,rq),
            'sm':{'na':True} if i in rq else explore(edges,i,rq,True),
            'um':{'na':True} if st in uq else explore(edges,i,utarget)})
    obj={'id':machine['id'],'gid':name,'T':T,'E':E,'reset':machine['reset'],'G':G,'graph':edges,'ugraph':univ,'rows':rows,
        'padding':[pad_symbols(G,g) for g in range(m)],
        'pc':[not any(r['g']==g and r['r'] and not r['u'] for r in rows) for g in range(m)],
        'pc_reset':[not any(r['g']==g and r['joint'] and r['r'] and not r['u'] for r in rows) for g in range(m)],
        'reversible':all(sorted(T[s][a] for s in range(n))==list(range(n)) for a in range(len(T[0])))}
    audit(obj)
    return obj

def run(profile):
    for m,gid,G in cases(profile): yield build(m,gid,G)

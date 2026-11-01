"""Separate route: literal sorted-label tables and sink elimination, no primary import."""
from common import M

def grammar_b(s):
    if s['scope']=='tiny':
        x=s['gi']; digits=[(x//(3**i))%3 for i in range(4)]
        return [[digits[2*q+a]-1 for a in range(2)] for q in range(2)]
    a=s['a']
    if s['gi']=='U': return [[0 for _ in range(a)]]
    if s['gi']=='ALT': return [[1 if x==0 else -1 for x in range(a)],[0 if x==1 else -1 for x in range(a)]]
    return [[1 if x==0 else 0 for x in range(a)],[0 if x!=0 else -1 for x in range(a)]]
def closure(adj,origin):
    got={origin}; old=set()
    while got!=old:
        old=set(got)
        for v in old:
            for _,w in adj[v]: got.add(w); M.add('graph_ops')
    return got

def eliminate(adj,vs):
    left=set(vs); rank={}; layer=0
    while True:
        sinks={v for v in left if not any(w in left for _,w in adj[v])}
        M.add('graph_ops',sum(len(adj[v])+1 for v in left))
        if not sinks: return left,rank
        for v in sinks: rank[v]=layer
        left-=sinks; layer+=1

def walk_cycle(adj,v,keep):
    visits={}; word=[]
    while v not in visits:
        visits[v]=len(word)
        choice=sorted((a,w) for a,w in adj[v] if w in keep)[0]
        word.append(choice[0]); v=choice[1]
    return word[:visits[v]],word[visits[v]:]

def build(s,fault=''):
    n=s['n']; gram=grammar_b(s); m=len(gram)
    if fault=='drop0': gram=[[w if a else -1 for a,w in enumerate(row)] for row in gram]
    if fault=='drop_self': gram=[[w if w!=q else -1 for w in row] for q,row in enumerate(gram)]
    e=[]
    for p in range(n):
        # CY is a circular successor list; SO is a sorted deletion list.
        labels=(list(range(p+1,n))+list(range(p+1))) if s['law']=='CY' else [y for y in range(n) if y!=p]
        M.add('labels',len(labels))
        for q in range(m):
            for a in range(s['a']):
                if gram[q][a]<0: continue
                y=labels[a]; M.add('labels')
                if fault=='shift_output': y=(y+1)%n
                e.append([p*m+q,a,y,y*m+gram[q][a]]); M.add('transitions')
    M.add('query_rows')
    return finish(s,gram,e)

def finish(s,g,e):
    m=len(g); size=m*s['n']; start=s['p']*m+s['q']
    ga=[[(a,w) for a,w in enumerate(row) if w>=0] for row in g]
    live,_=eliminate(ga,range(m))
    full=[[] for _ in range(size)]; av=[[] for _ in range(size)]
    for u,a,y,v in e:
        full[u].append((a,v))
        if u%m in live and v%m in live and y!=s['z']: av[u].append((a,v))
    tag='NO_NONEMPTY' if not ga[s['q']] else 'INFINITE' if s['q'] in live else 'NONEMPTY_FINITE_ONLY'
    r=dict(spec=s,grammar=g,edges=e,live=sorted(live),finite_tag=tag,reset_reachable=start in closure(full,0),status='EMPTY_INFINITE',bound=None,reachable=[],ranks=[],winning=[],witness={})
    if s['q'] not in live: return r
    R=closure(av,start); W,ranks=eliminate(av,R); r['reachable']=sorted(R)
    if start in W:
        pre,cy=walk_cycle(av,start,W)
        r.update(status='AVOID',winning=sorted(W),witness=dict(prefix=pre,cycle=cy))
    else:
        word=[]; v=start
        while ranks[v]>0:
            a,w=sorted((a,w) for a,w in av[v] if ranks[w]==ranks[v]-1)[0]; word.append(a); v=w
        a,y,w=sorted((a,y,w) for u,a,y,w in e if u==v and y==s['z'] and w%m in live)[0]
        la=[[(a,w) for a,w in row if w%m in live] for row in full]
        pre,cy=walk_cycle(la,w,{v for v in range(size) if v%m in live})
        r.update(status='FORCED',bound=ranks[start]+1,ranks=[[v,ranks[v]] for v in sorted(ranks)],witness=dict(avoid=word,hit=a,tailprefix=pre,tailcycle=cy))
    return r

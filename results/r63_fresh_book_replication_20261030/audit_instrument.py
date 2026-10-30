"""Second graph traversal and physical-cell lag/floor recount, no primary reducers."""
import collections,itertools
STANDARD=((6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30))

def graph(bodies,H):
    arcs=[];outgoing=collections.defaultdict(list);directions=collections.defaultdict(set)
    for index,h in enumerate(H):
        forward=dict(h['arrows']);backward={b:a for a,b in h['arrows']}
        for a,b,start,end,delta,m,edge in [(h['i'],h['j'],h['start'],h['end'],h['offset'],forward,index*2),
                                         (h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],backward,index*2+1)]:
            arc=dict(origin=a,dest=b,left=start,right=end,offset=delta,mapping=m,edge=edge)
            arcs.append(arc);outgoing[a].append(arc)
        directions[h['i'],h['j']].add(h['offset'])
    nc=0
    for first in range(len(H)):
        a=H[first];f=dict(a['arrows']);astd=(a['i'],a['j'],a['start'],a['other_start'],a['length']) in STANDARD
        for second in range(first+1,len(H)):
            b=H[second];g=dict(b['arrows']);bstd=(b['i'],b['j'],b['start'],b['other_start'],b['length']) in STANDARD
            if astd and bstd:continue
            for label in range(83):
                if label in f and label in g and f[label] in g and g[label] in f and g[f[label]]!=f[g[label]]:nc+=1
    support=conflicts=0
    for root in range(len(bodies)):
        for e in outgoing[root]:
            for f in outgoing[e['dest']]:
                if f['dest']==root:continue
                for g in outgoing[f['dest']]:
                    if g['dest']!=root or e['offset']+f['offset']+g['offset']!=0:continue
                    observed=set()
                    for t in range(e['left'],e['right']):
                        u=t+e['offset'];v=u+f['offset']
                        if f['left']<=u<f['right'] and g['left']<=v<g['right']:observed.add(bodies[root][t])
                    fails=0
                    for label in observed:
                        y=e['mapping'][label];z=f['mapping'][y];fails+=g['mapping'][z]!=label
                    conflicts+=fails
                    if not fails:support=max(support,len(observed))
    closures=0
    for root in range(len(bodies)):
        for initial in outgoing[root]:
            if initial['dest']<=root:continue
            stack=[(initial,{root,initial['dest']},initial['offset'],initial['left'],initial['right'],1)]
            while stack and closures<69:
                last,visited,shift,low,high,depth=stack.pop()
                for follow in reversed(outgoing[last['dest']]):
                    if closures>=69:break
                    if follow['edge']==(last['edge']^1):continue
                    left=max(low,follow['left']-shift);right=min(high,follow['right']-shift)
                    if right<=left:continue
                    if follow['dest']==root:
                        if depth<8 and shift+follow['offset']==0 and initial['edge']<(follow['edge']^1):closures+=1
                    elif depth<7 and follow['dest']>root and follow['dest'] not in visited:
                        stack.append((follow,visited|{follow['dest']},shift+follow['offset'],left,right,depth+1))
            if closures>=69:break
        if closures>=69:break
    return dict(passages=len(H),extras=sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in STANDARD for h in H),closures=closures,
                closure_status='AT_LEAST' if closures>=69 else 'EXACT',noncommuting=nc,triangle_agreements=support,triangle_failures=conflicts,max_offsets=max([len(x) for x in directions.values()],default=0))

def lag_cells(bodies):
    cells=[[] for _ in range(64)]
    for a,b in itertools.combinations(bodies,2):
        d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None)
        if d is None or d==0:continue
        for t,(x,y) in enumerate(zip(a,b)):
            if d<t<=d+64:cells[t-d-1].append(x==y)
    return [sum(c) for c in cells],[len(c) for c in cells]

def measure(bodies,H):
    g=graph(bodies,H);hits,opp=lag_cells(bodies);doubles=sum(a==b for s in bodies for a,b in zip(s,s[1:]))
    j=g['closure_status']!='UNKNOWN' and all([g['passages']>=18,g['extras']>=13,g['closures']>=69,g['noncommuting']>=119,g['triangle_agreements']>=25,g['triangle_failures']==0])
    c=None if not sum(opp[:4]) or not sum(opp[4:8]) else bool(j and doubles==0 and 45<=sum(hits[:32])<=95 and sum(hits[:4])*144<=sum(opp[:4])*6 and sum(hits[4:8])*144>=sum(opp[4:8])*8)
    return dict(**g,lag_hits=hits,lag_opportunities=opp,doubles=doubles,J5=j,C5=c,S2=sum(hits[:32]),E8=sum(hits[:8])/sum(hits[:32]) if sum(hits[:32]) else None)

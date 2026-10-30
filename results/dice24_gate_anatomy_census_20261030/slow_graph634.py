"""Independent explicit-position path and triangle recount on validation blocks."""
import itertools,collections
ANCHOR={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def recount(bodies,hits):
    edges=[];adj=collections.defaultdict(list);maps=[];extra=[];offsets=collections.defaultdict(set)
    for h in hits:
        i,j=h['i'],h['j'];x,y,n=h['start'],h['other_start'],h['length'];m={}
        for p in range(n):m[bodies[i][x+p]]=bodies[j][y+p]
        maps.append(m);extra.append((i,j,x,y,n) not in ANCHOR);offsets[i,j].add(y-x)
        for u,v,start,d,mp in ((i,j,x,y-x,m),(j,i,y,x-y,{v:k for k,v in m.items()})):
            e={'u':u,'v':v,'start':start,'end':start+n,'d':d,'map':mp,'index':len(edges)};edges.append(e);adj[u].append(e)
    noncommute=0
    for i in range(len(maps)):
        for j in range(i):
            if not (extra[i] or extra[j]):continue
            f,g=maps[i],maps[j]
            for x in f:
                if x in g and g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:noncommute+=1
    support=conflicts=0
    for e,f,g in itertools.product(edges,repeat=3):
        if e['v']!=f['u'] or f['v']!=g['u'] or g['v']!=e['u'] or f['v']==e['u'] or e['d']+f['d']+g['d']!=0:continue
        labels=set()
        for p in range(e['start'],e['end']):
            q=p+e['d'];r=q+f['d']
            if f['start']<=q<f['end'] and g['start']<=r<g['end']:labels.add(bodies[e['u']][p])
        if not labels:continue
        wrong=sum(g['map'][f['map'][e['map'][x]]]!=x for x in labels)
        conflicts+=wrong
        if wrong==0:support=max(support,len(labels))
    found=0;nodes=0;unknown=False
    def visit(root,vertices,path,positions,delta):
        nonlocal found,nodes,unknown
        nodes+=1
        if nodes>20000000:unknown=True;return
        for e in adj[vertices[-1]]:
            if e['index']==(path[-1]['index']^1):continue
            possible=[p for p in positions if e['start']<=p+delta<e['end']]
            if not possible:continue
            end=e['v'];shift=delta+e['d']
            if end==root:
                if len(path)+1<=8 and shift==0 and path[0]['index']<(e['index']^1):found+=1
            elif len(path)+1<8 and end>root and end not in vertices:
                visit(root,vertices+[end],path+[e],possible,shift)
            if found>=70 or unknown:return
    for root in range(len(bodies)):
        for e in adj[root]:
            if e['v']>root:visit(root,[root,e['v']],[e],list(range(e['start'],e['end'])),e['d'])
            if found>=70 or unknown:break
        if found>=70 or unknown:break
    return {'passages':len(hits),'extras':sum(extra),'noncommuting':noncommute,'triangle_agreements':support,'triangle_failures':conflicts,'closures':found,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT','max_offsets':max((len(x) for x in offsets.values()),default=0)}

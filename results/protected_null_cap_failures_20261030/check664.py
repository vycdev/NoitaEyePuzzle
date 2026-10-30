"""Independent physical, protected-map and measurement consumer for synthetic packets."""
from collections import Counter, defaultdict
from itertools import combinations

ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}

def physical(p):
    key=p['key']; decoded=[]; encoded=[]
    for msg, expected in zip(p['pt'],p['S']):
        if p['id']=='K0':
            initial=key['deck']; readers=key['read']; spare=next(x for x in range(83) if x not in readers)
        else:
            initial=[key['D'][v['offset']+i] for v,start in zip(key['voices'],key['initial']) for i in v['mul'][start]]; readers=key['read_global']
        for backwards in (False,True):
            deck=initial[:]; last=None; output=[]
            for value in (expected if backwards else msg):
                visible=deck[:]
                if p['id']=='K0' and last is not None and (place:=visible.index(last)) in readers:
                    visible[place],visible[spare]=visible[spare],visible[place]
                bank=[visible[x] for x in readers]
                letter=bank.index(value) if backwards else value
                symbol=value if backwards else bank[letter]
                output.append(letter if backwards else symbol)
                deck=[deck[x] for x in key['actions'][letter]]; last=symbol
            (decoded if backwards else encoded).append(output)
    assert encoded==p['S'] and decoded==p['pt']
    return sum(map(len,p['pt']))

def null_check(p,n):
    r=n['null_receipt']; perm=r['P']; assert sorted(perm)==list(range(83)) and r['proposals']==2048
    attempts=r['attempts']; stats=n['instrument']['bodyStats']; assert len(attempts)==len(stats)
    assert all(x['body']==i and x['attempts']==attempts[i] and 1<=attempts[i]<=100000 for i,x in enumerate(stats))
    if n.get('FAIL'):
        assert r['failed_body']==len(attempts)-1 and attempts[-1]==100000 and len(attempts)<=9
        return
    assert len(attempts)==9
    for i,(a,b) in enumerate(zip(p['S'],n['S'])):
        assert len(a)==len(b) and Counter(a)==Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
        prefixes=[]
        for j,c in enumerate(p['S']):
            if i==j:continue
            z=0
            while z<min(len(a),len(c)) and a[z]==c[z]: z+=1
            prefixes.append(z)
        assert a[:max(prefixes)+1]==b[:max(prefixes)+1]
    for h in p['H']:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
            for t in range(start,start+h['length']): assert n['S'][i][t]==perm[p['S'][i][t]]

def lags(S):
    hits=[0]*64; opp=[0]*64
    for i,j in combinations(range(len(S)),2):
        a,b=S[i],S[j]; size=min(len(a),len(b)); fork=0
        while fork<size and a[fork]==b[fork]:fork+=1
        if fork==0 or fork==size:continue
        for t in range(fork+1,min(size,fork+65)):
            k=t-fork-1;opp[k]+=1;hits[k]+=int(a[t]==b[t])
    return hits,opp

def graph(S,H):
    edges=[];adj=defaultdict(list); maps=[]; extras=[]; offsets=defaultdict(set)
    for h in H:
        i,j,x,y,n=(h[k] for k in ('i','j','start','other_start','length'))
        a,b=S[i][x:x+n],S[j][y:y+n]; pairs=sorted(set(zip(a,b))); m=dict(pairs)
        assert i<j and n>=24 and len(a)==len(b)==n and h['end']==x+n and h['other_end']==y+n and h['offset']==y-x
        assert len(set(m.values()))==len(m) and [list(z) for z in pairs]==h['arrows'] and len(m)==h['distinct'] and n-len(m)==h['strength']>=3
        assert sum(x==y for x,y in zip(a,b))==h['literal_equalities']<=n/4
        maps.append(m);extras.append((i,j,x,y,n) not in ANCHORS); offsets[i,j].add(y-x)
        for fr,to,start,delta,mapping in ((i,j,x,y-x,m),(j,i,y,x-y,{v:k for k,v in m.items()})):
            z=(fr,to,start,start+n,delta,mapping,len(edges));edges.append(z);adj[fr].append(z)
    noncom=0
    for u,v in combinations(range(len(H)),2):
        if extras[u] or extras[v]:
            f,g=maps[u],maps[v]
            noncom+=sum(f[g[z]]!=g[f[z]] for z in f.keys() & g.keys() if g[z] in f and f[z] in g)
    support=conflicts=0
    for e in edges:
        for f in adj[e[1]]:
            if f[1]==e[0]:continue
            for g in adj[f[1]]:
                if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
                lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
                if lo>=hi:continue
                correct=[g[5][f[5][e[5][z]]]==z for z in set(S[e[0]][lo:hi])]
                conflicts+=correct.count(False)
                if all(correct):support=max(support,len(correct))
    nodes=closures=0;unknown=False
    def walk(root,at,used,shift,lo,hi,first,last,depth):
        nonlocal nodes,closures,unknown
        nodes+=1
        if nodes>20000000:unknown=True;return
        for e in adj[at]:
            if e[6]==(last^1):continue
            left=max(lo,e[2]-shift);right=min(hi,e[3]-shift)
            if left>=right:continue
            if e[1]==root:
                if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):closures+=1
            elif depth+1<8 and e[1]>root and e[1] not in used:
                walk(root,e[1],used|{e[1]},shift+e[4],left,right,first,e[6],depth+1)
            if unknown or closures>=70:return
    for root in range(len(S)):
        for e in adj[root]:
            if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
            if unknown or closures>=70:break
        if unknown or closures>=70:break
    return {'passages':len(H),'extras':sum(extras),'noncommuting':noncom,'triangle_agreements':support,'triangle_failures':conflicts,'closures':closures,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if closures>=70 else 'EXACT','max_offsets':max(map(len,offsets.values()),default=0)}

def measure(p):
    g=graph(p['S'],p['H']);hits,opp=lags(p['S']); bounds=(0,4,8,16,32,64)
    counts=[sum(hits[a:b]) for a,b in zip(bounds,bounds[1:])];opps=[sum(opp[a:b]) for a,b in zip(bounds,bounds[1:])]
    S2=sum(hits[:32]); occ=[x/y if y else None for x,y in zip(counts,opps)]
    joint=(g['passages']>=18 and g['extras']>=13 and g['closures']>=69 and g['closure_status']!='UNKNOWN' and g['noncommuting']>=119 and g['triangle_agreements']>=25 and g['triangle_failures']==0)
    corner=45<=S2<=95 and occ[0] is not None and occ[1] is not None and occ[0]<=6/144 and occ[1]>=8/144
    return {**g,'raw_hits':hits,'raw_opportunities':opp,'counts':counts,'opportunities':opps,'occupancy':occ,'S2':S2,'J5':bool(joint),'C5':bool(joint and corner)}

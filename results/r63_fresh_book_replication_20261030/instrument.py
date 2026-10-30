"""707 independently expressed raw opportunities and graph/floor/corner reducers.

No producer measurement imports. Canonical passage discovery ancestry is shared;
literal slow discovery below is separately implemented for the preselected audit.
"""
import collections, hashlib, itertools, json

BASE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}

def digest(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def raw_lags(bodies):
    hits=[0]*64;opportunities=[0]*64
    for i,j in itertools.combinations(range(len(bodies)),2):
        a,b=bodies[i],bodies[j];limit=min(len(a),len(b));fork=0
        while fork<limit and a[fork]==b[fork]:fork+=1
        if fork==0 or fork==limit:continue
        for distance in range(1,65):
            position=fork+distance
            if position<limit:
                opportunities[distance-1]+=1
                if a[position]==b[position]:hits[distance-1]+=1
    return hits,opportunities

def raw_lags_audit(bodies):
    # Scan aligned physical cells first, then reduce distances; no primary calls.
    hit=collections.Counter();opp=collections.Counter()
    for a,b in itertools.combinations(bodies,2):
        mismatch=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),None)
        if mismatch is None or mismatch==0:continue
        for t,(x,y) in enumerate(zip(a,b)):
            d=t-mismatch
            if 1<=d<=64:opp[d]+=1;hit[d]+=int(x==y)
    return [hit[k] for k in range(1,65)],[opp[k] for k in range(1,65)]

def canonical_maps(bodies,passages):
    seen=set()
    for h in passages:
        key=(h['i'],h['j'],h['start'],h['end'],h['offset'])
        assert key not in seen;seen.add(key)
        assert 0<=h['i']<h['j']<len(bodies)
        assert h['end']-h['start']==h['length']==h['other_end']-h['other_start']
        assert h['other_start']-h['start']==h['other_end']-h['end']==h['offset']
        a=bodies[h['i']][h['start']:h['end']];b=bodies[h['j']][h['other_start']:h['other_end']]
        assert len(a)==len(b)==h['length']
        mapping={};inverse={}
        for x,y in zip(a,b):
            assert x not in mapping or mapping[x]==y
            assert y not in inverse or inverse[y]==x
            mapping[x]=y;inverse[y]=x
        assert sorted(map(list,mapping.items()))==h['arrows'],'incomplete canonical map'
        assert h['distinct']==len(mapping) and h['strength']==len(a)-len(mapping)
        assert h['literal_equalities']==sum(x==y for x,y in zip(a,b))

def graph(bodies,passages):
    canonical_maps(bodies,passages)
    directed=[];adj=collections.defaultdict(list);offsets=collections.defaultdict(set)
    standard=[];maps=[]
    for index,h in enumerate(passages):
        f=dict(h['arrows']);maps.append(f)
        standard.append((h['i'],h['j'],h['start'],h['other_start'],h['length']) in BASE)
        offsets[h['i'],h['j']].add(h['offset'])
        for a,b,lo,hi,delta,m,eid in [
            (h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*index),
            (h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*index+1)]:
            edge=(a,b,lo,hi,delta,m,eid);directed.append(edge);adj[a].append(edge)
    noncommuting=0
    for i,j in itertools.combinations(range(len(maps)),2):
        if standard[i] and standard[j]:continue
        f,g=maps[i],maps[j]
        for x in set(f)&set(g):
            if g[x] in f and f[x] in g:noncommuting+=f[g[x]]!=g[f[x]]
    triangle_support=triangle_conflicts=0
    for e in directed:
        for f in adj[e[1]]:
            if f[1]==e[0]:continue
            for g in adj[f[1]]:
                if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
                low=max(e[2],f[2]-e[4],g[2]-e[4]-f[4])
                high=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
                labels=set(bodies[e[0]][low:high]) if high>low else set()
                bad=sum(g[5][f[5][e[5][x]]]!=x for x in labels)
                triangle_conflicts+=bad
                if not bad:triangle_support=max(triangle_support,len(labels))
    known=0
    def paths(root,last,visited,shift,low,high,first,depth):
        nonlocal known
        for edge in adj[last[1]]:
            if known>=69:return
            if edge[6]==(last[6]^1):continue
            left=max(low,edge[2]-shift);right=min(high,edge[3]-shift)
            if left>=right:continue
            if edge[1]==root:
                if depth+1<=8 and shift+edge[4]==0 and first<(edge[6]^1):known+=1
            elif depth+1<8 and edge[1]>root and edge[1] not in visited:
                paths(root,edge,visited|{edge[1]},shift+edge[4],left,right,first,depth+1)
    for root in range(len(bodies)):
        for edge in adj[root]:
            if edge[1]>root and known<69:paths(root,edge,{root,edge[1]},edge[4],edge[2],edge[3],edge[6],1)
    return dict(passages=len(passages),extras=sum(not x for x in standard),closures=known,
                closure_status='AT_LEAST' if known>=69 else 'EXACT',noncommuting=noncommuting,
                triangle_agreements=triangle_support,triangle_failures=triangle_conflicts,
                max_offsets=max(map(len,offsets.values()),default=0))

def classify(g,hits,opportunities,doubles):
    joint=None if g['closure_status']=='UNKNOWN' else bool(g['passages']>=18 and g['extras']>=13 and g['closures']>=69 and g['noncommuting']>=119 and g['triangle_agreements']>=25 and g['triangle_failures']==0)
    early=sum(opportunities[:4]);nxt=sum(opportunities[4:8]);s2=sum(hits[:32])
    corner=None if joint is None or early<=0 or nxt<=0 else bool(joint and doubles==0 and 45<=s2<=95 and 144*sum(hits[:4])<=6*early and 144*sum(hits[4:8])>=8*nxt)
    return joint,corner

def measure(packet):
    bodies=packet['S'];hits,opp=raw_lags(bodies);g=graph(bodies,packet['H'])
    doubles=sum(x==y for s in bodies for x,y in zip(s,s[1:]));joint,corner=classify(g,hits,opp,doubles);s2=sum(hits[:32])
    return dict(trial=packet['trial'],id=packet['id'],language=packet['language'],book=packet['book']['id'],
                source_hash=packet['source_hash'],key_hash=packet['key_hash'],deck_hash=digest(packet['key']['deck']),
                core_hash=packet.get('core_hash'),J5=joint,C5=corner,S2=s2,E8=sum(hits[:8])/s2 if s2 else None,
                lag_hits=hits,lag_opportunities=opp,doubles=doubles,**g)

def slow_discover(bodies):
    cuts=[]
    for i,a in enumerate(bodies):
        prefixes=[]
        for b in bodies[:i]:
            prefixes.append(next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b))))
        cuts.append(max(prefixes,default=0))
    result=[]
    for i,j in itertools.combinations(range(len(bodies)),2):
        a,b=bodies[i],bodies[j]
        for offset in range(1-len(a),len(b)):
            low=max(cuts[i],cuts[j]-offset,0,-offset);high=min(len(a),len(b)-offset)
            if high-low<24:continue
            previous=-1
            for start in range(low,high):
                forward={};back={};pos=start;equal=0
                while pos<high:
                    x,y=a[pos],b[pos+offset]
                    if x in forward and forward[x]!=y or y in back and back[y]!=x:break
                    forward[x]=y;back[y]=x;equal+=int(x==y);pos+=1
                size=pos-start
                if pos!=previous and size>=24 and 4*equal<=size and size-len(forward)>=3:
                    result.append(dict(i=i,j=j,start=start,end=pos,other_start=start+offset,other_end=pos+offset,offset=offset,length=size,strength=size-len(forward),distinct=len(forward),literal_equalities=equal,arrows=[list(x) for x in sorted(forward.items())]))
                previous=pos
    return result

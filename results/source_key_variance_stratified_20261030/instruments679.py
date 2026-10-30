"""Own scientific counters; independent recount and physical routes. No target reads."""
import collections
import itertools
from run679 import FIELDS, ARMS, js_hash

LENGTHS=(98,102,117,101,136,123,118,119,113)
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
FLOORS=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25)
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
BINS=((0,4),(4,8),(8,16),(16,32),(32,64))

def prefix(a,b):
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:return i
    return min(len(a),len(b))

def anchor(h):
    return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE

def lags(S):
    hits=[0]*64;opps=[0]*64
    for a,b in itertools.combinations(S,2):
        d=prefix(a,b)
        if d==0 or d==min(len(a),len(b)):continue
        for lag in range(1,65):
            t=d+lag
            if t<min(len(a),len(b)):
                opps[lag-1]+=1;hits[lag-1]+=a[t]==b[t]
    return hits,opps

def graph(S,H,node_cap=20000000):
    maps=[dict(h['arrows']) for h in H]
    nc=0;offsets=collections.defaultdict(set);adj=collections.defaultdict(list)
    for index,h in enumerate(H):
        f=maps[index]
        offsets[h['i'],h['j']].add(h['offset'])
        for j,g in enumerate(maps[:index]):
            if anchor(h) and anchor(H[j]):continue
            nc+=sum(f[g[a]]!=g[f[a]] for a in f.keys()&g.keys() if g[a] in f and f[a] in g)
        forward=(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*index)
        reverse=(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*index+1)
        adj[forward[0]].append(forward);adj[reverse[0]].append(reverse)
    best=conflicts=0
    for a in range(len(S)):
        for e in adj[a]:
            b=e[1]
            for f in adj[b]:
                if f[1]==a:continue
                for g in adj[f[1]]:
                    if g[1]!=a or e[4]+f[4]+g[4]:continue
                    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4])
                    hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
                    labels=set(S[a][lo:hi]) if lo<hi else set()
                    bad=sum(g[5][f[5][e[5][x]]]!=x for x in labels)
                    conflicts+=bad
                    if bad==0:best=max(best,len(labels))
    count=nodes=0;unknown=False
    def visit(root,at,seen,shift,left,right,first,last,depth):
        nonlocal count,nodes,unknown
        nodes+=1
        if nodes>node_cap:unknown=True;return
        for e in adj[at]:
            if e[6]==(last^1):continue
            lo=max(left,e[2]-shift);hi=min(right,e[3]-shift)
            if lo>=hi:continue
            if e[1]==root:
                if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):count+=1
            elif depth+1<8 and e[1]>root and e[1] not in seen:
                visit(root,e[1],seen|{e[1]},shift+e[4],lo,hi,first,e[6],depth+1)
            if count>=69 or unknown:return
    for root in range(len(S)):
        for e in adj[root]:
            if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
            if count>=69 or unknown:break
        if count>=69 or unknown:break
    return dict(passages=len(H),extras=sum(not anchor(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),
        noncommuting=nc,triangle_agreements=best,triangle_failures=conflicts,closures=count,
        closure_status='UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT')

def classify(g,hits,opps,doubles):
    floors={f:g[f]>=v and not(f=='closures' and g['closure_status']=='UNKNOWN') and
            not(f=='triangle_agreements' and g['triangle_failures']!=0) for f,v in FLOORS.items()}
    j=all(floors.values());s2=sum(hits[:32]);early=sum(hits[:4]);nxt=sum(hits[4:8])
    oe=sum(opps[:4]);on=sum(opps[4:8])
    c=j and doubles==0 and 45<=s2<=95 and oe>0 and on>0 and 144*early<=6*oe and 144*nxt>=8*on
    return dict(hits=floors,J5=int(j),C5=int(c),S2=s2,E8=sum(hits[:8])/s2 if s2 else None,
        E8_numerator=sum(hits[:8]),E8_denominator=s2,doubles=doubles,lag_counts=hits,opportunities=opps,
        bin_counts=[sum(hits[a:b]) for a,b in BINS],bin_opportunities=[sum(opps[a:b]) for a,b in BINS])

def measure(p,strict=True):
    S,H=p['S'],p['H']
    if strict:
        assert tuple(map(len,S))==LENGTHS
        assert tuple(prefix(a,b) for a,b in itertools.combinations(S,2))==PREFIX
        assert all(type(x) is int and 0<=x<83 for b in S for x in b)
    g=graph(S,H);h,o=lags(S)
    out={**g,**classify(g,h,o,sum(x==y for b in S for x,y in zip(b,b[1:])))}
    out.update({k:p[k] for k in ('language','row','column','arm','source_hash','scientific_key_hash') if k in p})
    return out

def rediscover(S):
    """Slow route: rebuild a fresh partial bijection at every candidate start."""
    cuts=[max([0]+[prefix(s,t) for t in S[:i]]) for i,s in enumerate(S)]
    found=[]
    for i,a in enumerate(S):
        for j in range(i+1,len(S)):
            b=S[j]
            for offset in range(1-len(a),len(b)):
                begin=max(cuts[i],cuts[j]-offset,0,-offset);end=min(len(a),len(b)-offset)
                if end-begin<24:continue
                last=-1
                for left in range(begin,end):
                    f={};g={};right=left;equal=0
                    while right<end:
                        x,y=a[right],b[right+offset]
                        if x in f and f[x]!=y or y in g and g[y]!=x:break
                        f[x]=y;g[y]=x;equal+=x==y;right+=1
                    L=right-left
                    if right!=last and L>=24 and equal*4<=L and L-len(f)>=3:
                        found.append(dict(i=i,j=j,start=left,end=right,other_start=left+offset,other_end=right+offset,
                            offset=offset,length=L,strength=L-len(f),distinct=len(f),literal_equalities=equal,
                            arrows=[list(x) for x in sorted(f.items())]))
                    last=right
    return found

def recount(S,H):
    """Independent explicit directed-edge tables, stack cycles and position scan."""
    outgoing=[[] for _ in S];edges=[];nc=0;offsetsets={}
    for index,h in enumerate(H):
        mapping={x:y for x,y in h['arrows']}
        for old in H[:index]:
            if anchor(h) and anchor(old):continue
            previous={x:y for x,y in old['arrows']}
            for label in range(83):
                if label in mapping and label in previous:
                    x=previous[label];y=mapping[label]
                    if x in mapping and y in previous and mapping[x]!=previous[y]:nc+=1
        offsetsets.setdefault((h['i'],h['j']),set()).add(h['offset'])
        for back in (False,True):
            src=h['j'] if back else h['i'];dst=h['i'] if back else h['j']
            left=h['other_start'] if back else h['start'];right=left+h['length']
            d=-h['offset'] if back else h['offset']
            m={v:k for k,v in mapping.items()} if back else mapping
            e=dict(src=src,dst=dst,left=left,right=right,d=d,m=m,code=2*index+int(back))
            outgoing[src].append(e);edges.append(e)
    tri=bad=0
    for e in edges:
        for f in outgoing[e['dst']]:
            if f['dst']==e['src']:continue
            for z in outgoing[f['dst']]:
                if z['dst']!=e['src'] or e['d']+f['d']+z['d']!=0:continue
                lo=max(e['left'],f['left']-e['d'],z['left']-e['d']-f['d'])
                hi=min(e['right'],f['right']-e['d'],z['right']-e['d']-f['d'])
                labels=set(S[e['src']][t] for t in range(lo,hi))
                disagreement=0
                for v in labels:
                    v1=e['m'][v];v2=f['m'][v1];v3=z['m'][v2]
                    disagreement+=v3!=v
                bad+=disagreement
                if not disagreement:tri=max(tri,len(labels))
    count=nodes=0;capped=False
    for root in range(len(S)):
        stack=[(e['dst'],1<<root|1<<e['dst'],e['d'],e['left'],e['right'],e['code'],e['code'],1)
               for e in reversed(outgoing[root]) if e['dst']>root]
        while stack and count<69:
            at,mask,d,lo,hi,first,last,depth=stack.pop();nodes+=1
            if nodes>20000000:capped=True;break
            branches=[]
            for e in outgoing[at]:
                if e['code']==last^1:continue
                lower=max(lo,e['left']-d);upper=min(hi,e['right']-d)
                if lower>=upper:continue
                if e['dst']==root:
                    if depth<8 and d+e['d']==0 and first<e['code']^1:count+=1
                    if count>=69:break
                elif depth<7 and e['dst']>root and not (mask>>e['dst']&1):
                    branches.append((e['dst'],mask|1<<e['dst'],d+e['d'],lower,upper,first,e['code'],depth+1))
            stack.extend(reversed(branches))
        if count>=69 or capped:break
    h=[0]*64;o=[0]*64
    for j in range(len(S)):
        for i in range(j):
            a,b=S[i],S[j];d=0
            while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
            if d<=0 or d==min(len(a),len(b)):continue
            for pos in range(d+1,min(d+65,len(a),len(b))):
                o[pos-d-1]+=1
                if a[pos]==b[pos]:h[pos-d-1]+=1
    g=dict(passages=len(H),extras=len([p for p in H if not anchor(p)]),max_offsets=max([0]+[len(x) for x in offsetsets.values()]),
        closures=count,closure_status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT',
        noncommuting=nc,triangle_agreements=tri,triangle_failures=bad)
    # Express predicates separately, including integer opportunities.
    floorhits={k:g[k]>=v for k,v in FLOORS.items()}
    floorhits['closures'] &= not capped
    floorhits['triangle_agreements'] &= bad==0
    doubles=sum(S[i][t]==S[i][t-1] for i in range(len(S)) for t in range(1,len(S[i])))
    s2=sum(h[k] for k in range(32));oe=sum(o[k] for k in range(4));on=sum(o[k] for k in range(4,8))
    j=int(all(floorhits.values()))
    c=int(bool(j and not doubles and 45<=s2<=95 and oe and on and
               sum(h[:4])*144<=oe*6 and sum(h[4:8])*144>=on*8))
    return {**g,'hits':floorhits,'J5':j,'C5':c,'S2':s2,'E8':sum(h[:8])/s2 if s2 else None,
        'E8_numerator':sum(h[:8]),'E8_denominator':s2,'doubles':doubles,'lag_counts':h,'opportunities':o,
        'bin_counts':[sum(h[a:b]) for a,b in BINS],'bin_opportunities':[sum(o[a:b]) for a,b in BINS]}

def inverse(p):
    assert sorted(p)==list(range(len(p)))
    out=[0]*len(p)
    for i,x in enumerate(p):out[x]=i
    return out

def physical(k,seq,decode=False):
    """Label positions updated by inverse pulls, independently of factory deck pulls."""
    pos=inverse(k['deck']);moves=[inverse(x) for x in k['actions']];blank=inverse(k['S'])
    pending=[None]*k['d'];last=None;out=[]
    for value in seq:
        shift=sum(1+x for x in pending if x is not None) if k['kind']=='RAIL' else 0
        sites=[2*((a+shift)%41) if k['kind']=='RAIL' else p for a,p in enumerate(k['read'])]
        if k['guard'] and last is not None:
            sites=[k['spare'] if p==pos[last] else p for p in sites]
        if decode:
            token=sites.index(pos[value]);face=value;out.append(token)
        else:
            token=value;assert 0<=token<len(sites)
            face=pos.index(sites[token]);out.append(face)
        committed=pending.pop(0) if pending else token
        pull=blank if committed is None else moves[committed]
        pos=[pull[x] for x in pos]
        if k['d']:pending.append(token)
        last=face
    return out

def assert_reuse(sources,keys,packets,dimensions):
    sm={(s['q']['language'],s['q']['row']):s for s in sources}
    km={(k['q']['language'],k['q']['column']):k for k in keys}
    assert len(sm)==len(sources) and len(km)==len(keys)
    seen=set()
    for p in packets:
        l,i,j,a=p['language'],p['row'],p['column'],p['arm']
        assert (l,i,j,a) not in seen;seen.add((l,i,j,a))
        s,k=sm[l,i],km[l,j];key=k['arms'][a]
        assert p['source_seed']==s['q']['seed'] and p['key_seed']==k['q']['seed']
        assert p['source_hash']==s['source_hash']==js_hash(dict(pt=p['pt'],alphabet=s['source']['alphabet']))
        assert p['complete_source_hash']==s['complete_source_hash']==js_hash(s['source'])
        assert p['key']==key and p['scientific_key_hash']==k['hashes'][a]==js_hash({f:key[f] for f in FIELDS})
        assert p['complete_key_hash']==k['complete_key_hashes'][a]==js_hash(key)
        assert len(key['read'])==len(key['actions'])==len(s['source']['alphabet'])==(27 if l=='en' else 30)
        assert key['deck']==k['core']['deck'] and p['core_hash']==k['core_hash']==js_hash(k['core'])
        assert p['common_deck_hash']==k['common_deck_hash']==js_hash(key['deck'])
        assert p['status']=='ACCEPTED'
    for l,(n,m) in dimensions.items():
        assert {(i,j,a) for ll,i,j,a in seen if ll==l}==set(itertools.product(range(n),range(m),ARMS))
    return len(seen)

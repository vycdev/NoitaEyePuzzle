"""Separate tuple-index/sliding-map discovery from913; independent graph recount."""
from control915 import *
from itertools import combinations
def independent_windows(pt):
    # Index exact 24-tuples, then extend; no native shift scanner is used.
    ws = []
    for i, a in enumerate(pt):
        index = collections.defaultdict(list)
        for s in range(len(a)-23):
            index[tuple(a[s:s+24])].append(s)
        for j in range(i+1, 9):
            b = pt[j]
            for u in range(len(b)-23):
                for s in index.get(tuple(b[u:u+24]), []):
                    if s == u or (s and u and a[s-1] == b[u-1]):
                        continue
                    n = 24
                    while s+n < len(a) and u+n < len(b) and a[s+n] == b[u+n]:
                        n += 1
                    ws.append((i, j, s, u, n))
    return sorted(ws)

def lcp(a, b):
    return next((t for t, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))

def independent_late(ct):
    lag = [sum(a[f+k] == b[f+k] for a, b in combinations(ct, 2)
               for f in [lcp(a, b)] if 0 < f < min(len(a), len(b))
               and f+k < min(len(a), len(b))) for k in range(1, 65)]
    bins = [sum(lag[a-1:b]) for a, b in BINS]
    S2 = sum(lag[:32])
    gaps = [sum(a[t] == a[t-g] for a in ct for t in range(g, len(a))) for g in range(2, 13)]
    doubles = sum(a[t] == a[t-1] for a in ct for t in range(1, len(a)))
    tests = [(S2>=45, 'S2<45'), (S2<=95, 'S2>95'), (bins[0]<=6, 'bin0>6'),
             (bins[1]>=8, 'bin1<8'), (bins[2]<=24, 'bin2>24'),
             (bins[3]>=28, 'bin3<28'), (bins[4]<=24, 'bin4>24')]
    why = next((s for ok, s in tests if not ok), 'PASS')
    return dict(lag=lag, bins=bins, S2=S2, gap_counts=gaps, doubles=doubles,
                LATE5=why=='PASS', first_fail=why,
                JOINT51=why=='PASS' and 2<=gaps[0]<=8 and 3<=gaps[1]<=15 and 18<=gaps[2]<=34)

def independent_discover(ct):
    # Sliding maximal bijective intervals, rather than the native scanner's
    # restart-at-every-position algorithm. Each removal updates both maps.
    cuts = [max([lcp(ct[i], ct[j]) for i in range(j)], default=0) for j in range(9)]
    hits = []
    for i, a in enumerate(ct):
        for j in range(i+1, 9):
            b = ct[j]
            for d in range(1-len(a), len(b)):
                begin, end = max(cuts[i], cuts[j]-d), min(len(a), len(b)-d)
                if end-begin < 24:
                    continue
                left = begin
                forward, backward, count = {}, {}, {}
                literal = 0
                def emit(right):
                    n = right-left
                    if n>=24 and n-len(forward)>=3 and 4*literal<=n:
                        hits.append((i, j, left, right, d, n-len(forward), literal))
                for right in range(begin, end):
                    x, y = a[right], b[right+d]
                    if (x in forward and forward[x]!=y) or (y in backward and backward[y]!=x):
                        emit(right)
                        while (x in forward and forward[x]!=y) or (y in backward and backward[y]!=x):
                            oldx, oldy = a[left], b[left+d]
                            literal -= oldx == oldy
                            count[oldx] -= 1
                            if not count[oldx]:
                                del count[oldx], forward[oldx], backward[oldy]
                            left += 1
                    forward[x], backward[y] = y, x
                    count[x] = count.get(x, 0)+1
                    literal += x == y
                emit(end)
    return sorted(hits)

def map_from_hits(ct,hs):
    # Graph connected components by BFS, separate from primary union-find.
    offsets=[sum(map(len,ct[:i]))for i in range(9)];adj=collections.defaultdict(set);spans=collections.defaultdict(list)
    for i,j,s,t,d,rich,lit in hs:
        spans[i,j,d].append((s,t))
        for x in range(s,t):
            a,b=offsets[i]+x,offsets[j]+x+d;adj[a].add(b);adj[b].add(a)
    M=0
    for v in spans.values():
        end=-1
        for s,t in sorted(v):
            if s>=end:M+=1
            end=max(end,t)
    owners=[b for b,x in enumerate(ct)for _ in x];seen=set();groups=[]
    for x in adj:
        if x in seen:continue
        stack=[x];seen.add(x);g=[]
        while stack:
            a=stack.pop();g.append(owners[a])
            for y in adj[a]:
                if y not in seen:seen.add(y);stack.append(y)
        groups.append(g)
    R=sum(map(len,groups));J=len(groups);largest=max(map(len,groups),default=0);unused=9-len({b for g in groups for b in g});confined=all(set(g)<={0,1,2}or set(g)<={4,6,7,8}for g in groups)
    return dict(CMAP=M>=12 and largest<=5 and unused>=2 and confined and 327<=R<=399 and 100<=J<=122,ciphertext_map=dict(M=M,R=R,J=J,largest=largest,unused=unused,confined=confined,hits=len(hs)))
def recount():
    clock('VALIDATION_BEFORE');t=time.monotonic();errors=[];rs=[];ns=[];checked=collections.Counter();nh=0;nw=0;inverse=0
    for line in(G/'control/packets.jsonl').open():
        p=json.loads(line);r=p['row'];(ns if r['is_null']else rs).append(r)
        if r['index']>=128 and not r['CMAP']and not r['C']:continue
        cell='null'if r['is_null']else'parent';checked[cell]+=1
        hs=independent_discover(p['ct']);ws=independent_windows(p['pt']);nh+=len(hs);nw+=len(ws)
        if hs!=sorted(discover(p['ct'])):errors.append([r['packet_id'],'DISCOVERY'])
        if ws!=windows(p['pt']):errors.append([r['packet_id'],'SOURCE_WINDOWS'])
        got=independent_late(p['ct']);got.update(map_from_hits(p['ct'],hs));got['no_double']=got['doubles']==0;got['C']=bool(got['CMAP']and got['LATE5']and got['no_double'])
        got['source_passages']=len(ws);got['transported']=sum(any(a==i and b==j and d==u-s and lo<=s and s+n<=hi for a,b,lo,hi,d,rich,lit in hs)for i,j,s,u,n in ws)
        for k,v in got.items():
            if r[k]!=v:errors.append([r['packet_id'],k,r[k],v])
        ct,g=encode(p['pt'],p['key']);inverse+=9
        if ct!=p['ct']:errors.append([r['packet_id'],'ENCODE'])
    old=json.loads((P/'CONTROLS.json').read_text());rebuild=dict(status=final_label(rs,ns,errors),parent=summarize(rs),null=summarize(ns))
    for k,v in rebuild.items():
        if old[k]!=v:errors.append(['SUMMARY',k])
    out=dict(status='PASS'if not errors else'FAILED_CONTROL',errors=errors,packets_per_cell=dict(checked),discovery_passages=nh,source_passages=nw,inverse_bodies=inverse,all_rows=2048,rebuilt_label=final_label(rs,ns,errors),rebuilt_events=dict(parent=rebuild['parent']['events'],null=rebuild['null']['events']),seconds=charge('recount',t))
    save('RECOUNT.json',out);clock('VALIDATION_CHECKPOINT',errors=len(errors),checked=dict(checked));return out
if __name__=='__main__':recount()

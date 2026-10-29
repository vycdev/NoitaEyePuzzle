"""Independent statistics and graph counters for step141; no scorer imports.

Definitions are the published card-v2/v3 rules. Historical scorer source was
consulted to disambiguate masks, traversal scope and AT_LEAST/UNKNOWN semantics.
"""
from collections import Counter, defaultdict
from itertools import combinations
import math
import statistics
import time
from model import N, OPEN, lcp

LIMITS = dict(passages=18, extras=13, max_offsets=4, closures=69,
              noncommuting=119, triangle_agreements=25)
AE = {(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}

def pearson(values, bins):
    c = Counter(values)
    n = c.total()
    return (bins*sum(v*v for v in c.values()) - n*n)/n if n else None

def rank_vector(v):
    positions = defaultdict(list)
    for at, x in enumerate(sorted(v)):
        positions[x].append(at+1)
    ranks = {x:statistics.mean(ids) for x, ids in positions.items()}
    return [ranks[x] for x in v]

def spearman(x, y):
    x, y = rank_vector(x), rank_vector(y)
    ax, ay = statistics.mean(x), statistics.mean(y)
    dx, dy = [a-ax for a in x], [b-ay for b in y]
    return math.fsum(a*b for a,b in zip(dx,dy))/math.sqrt(math.fsum(a*a for a in dx)*math.fsum(b*b for b in dy))

def scalar_values(S, H):
    repeat = [set() for _ in S]
    for h in H:
        repeat[h['i']].update(range(h['start'], h['end']))
        repeat[h['j']].update(range(h['other_start'], h['other_end']))
    masks = [[set(range(o)) for o in OPEN], [set(range(o))|r for o,r in zip(OPEN,repeat)]]
    out = dict(flatness=pearson([x for s in S for x in s], N))
    for name, mask in zip(['b','bc'], masks):
        kept = [x for i,s in enumerate(S) for t,x in enumerate(s) if t not in mask[i]]
        adjacent = [(x,y) for i,s in enumerate(S) for t,(x,y) in enumerate(zip(s,s[1:]))
                    if t not in mask[i] and t+1 not in mask[i]]
        out[name] = pearson(kept, N)
        out['T_'+name] = pearson(adjacent, N*(N-1))
    counts = [Counter(s[o:]) for s,o in zip(S,OPEN)]
    east = sum((counts[i] for i in range(0,9,2)),Counter())
    west = sum((counts[i] for i in range(1,9,2)),Counter())
    out['EW_b'] = spearman([east[x] for x in range(N)],[west[x] for x in range(N)])
    out['doubles'] = sum(x==y for s in S for x,y in zip(s,s[1:]))
    n = [len(s)-o for s,o in zip(S,OPEN)]
    cross = sum(N*sum(counts[i][x]*counts[j][x] for x in range(N))-n[i]*n[j]
                for i,j in combinations(range(9),2))
    out['C6'] = 2*cross/sum(n)
    return out

def onset(S):
    lag = [0]*64
    opportunities = [0]*64
    starts = []
    rows = []
    historical_rows = []
    total25 = 0
    drop = 0
    for i,j in combinations(range(len(S)),2):
        first = lcp(S[i],S[j])
        end = min(len(S[i]),len(S[j]))
        if first < end:
            stop = min(end,first+25)
            count = sum(S[i][t]==S[j][t] for t in range(first,stop))
            historical_rows.append(dict(i=i,j=j,divergence=first,start=first,end=stop,count=count))
            total25 += count
        if first == 0 or first == end:
            continue
        returns = []
        for d in range(1,min(64,end-first-1)+1):
            opportunities[d-1] += 1
            if S[i][first+d] == S[j][first+d]:
                lag[d-1] += 1
                if d <= 32:
                    returns.append(d)
        if returns:
            starts.append(returns[0])
        if (i,j) != (0,1):
            drop += len(returns)
        rows.append(dict(i=i,j=j,divergence=first,start=first+1,end=min(end,first+33),count=len(returns),distances=returns))
    S2 = sum(lag[:32])
    bins = [sum(lag[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
    return dict(S2=S2, E8=sum(lag[:8])/S2 if S2 else None,
                P8=sum(x<=8 for x in starts)/len(starts) if starts else None,
                median_onset=statistics.median(starts) if starts else None,
                pairs_with_returns=len(starts),lag_counts=lag,opportunities=opportunities,bins=bins,
                drop_E1W1=drop,historical25=total25,opportunities25=sum(r['end']-r['start'] for r in historical_rows),
                rows=rows,historical_rows=historical_rows,opportunities32=sum(opportunities[:32]),
                drop_opportunities32=sum(r['end']-r['start'] for r in rows if (r['i'],r['j']) != (0,1)))

def is_ae(h):
    return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE

def edges(H):
    result = []
    for index,h in enumerate(H):
        f = dict(h['arrows'])
        result.append(dict(src=h['i'],dst=h['j'],lo=h['start'],hi=h['end'],off=h['offset'],mapping=f,code=2*index))
        result.append(dict(src=h['j'],dst=h['i'],lo=h['other_start'],hi=h['other_end'],off=-h['offset'],mapping={v:k for k,v in f.items()},code=2*index+1))
    return result

def structure(S, H):
    offsets = defaultdict(set)
    for h in H:
        offsets[h['i'],h['j']].add(h['offset'])
    nc = 0
    for a,b in combinations(H,2):
        if is_ae(a) and is_ae(b):
            continue
        f,g = dict(a['arrows']),dict(b['arrows'])
        for x in f.keys() & g.keys():
            fg,gf = f.get(g[x]),g.get(f[x])
            if fg is not None and gf is not None:
                nc += fg != gf
    es = edges(H)
    adj = defaultdict(list)
    for e in es:
        adj[e['src']].append(e)
    best = failures = 0
    for e in es:
        for f in adj[e['dst']]:
            if f['dst'] == e['src']:
                continue
            d = e['off']
            lo,hi = max(e['lo'],f['lo']-d),min(e['hi'],f['hi']-d)
            if lo >= hi:
                continue
            for g in adj[f['dst']]:
                if g['dst'] != e['src'] or d+f['off']+g['off'] != 0:
                    continue
                left = max(lo,g['lo']-d-f['off'])
                right = min(hi,g['hi']-d-f['off'])
                if left >= right:
                    continue
                labels = set(S[e['src']][left:right])
                bad = sum(g['mapping'][f['mapping'][e['mapping'][x]]] != x for x in labels)
                failures += bad
                if bad == 0:
                    best = max(best,len(labels))
    # Enumerate simple cycles with the smallest message as root. Traversal
    # orientation is canonical by first edge code versus inverse closing code.
    # Stop at the frozen lower bound69. Incomplete time caps remain UNKNOWN.
    count = nodes = 0
    begin = time.monotonic()
    status = 'EXACT'
    stop = False
    for root in range(len(S)):
        if stop:
            break
        for e in adj[root]:
            if e['dst'] <= root:
                continue
            stack = [(e['dst'],frozenset([root,e['dst']]),e['off'],e['lo'],e['hi'],e['code'],e['code'],1)]
            while stack and not stop:
                node,seen,offset,lo,hi,first,last,depth = stack.pop()
                nodes += 1
                if nodes % 16384 == 0 and time.monotonic()-begin > 10:
                    status,stop = 'UNKNOWN',True
                    break
                for f in adj[node]:
                    if f['code'] == last^1:
                        continue
                    left,right = max(lo,f['lo']-offset),min(hi,f['hi']-offset)
                    if left >= right:
                        continue
                    shift = offset+f['off']
                    if f['dst'] == root:
                        if 2 <= depth+1 <= 8 and shift == 0 and first < f['code']^1:
                            count += 1
                            if count == 69:
                                status,stop = 'AT_LEAST',True
                                break
                    elif depth+1 < 8 and f['dst'] > root and f['dst'] not in seen:
                        stack.append((f['dst'],seen|{f['dst']},shift,left,right,first,f['code'],depth+1))
            if stop:
                break
    out = dict(passages=len(H),extras=sum(not is_ae(h) for h in H),
               max_offsets=max(map(len,offsets.values()),default=0),closures=count,closure_status=status,
               noncommuting=nc,triangle_agreements=best,triangle_failures=failures)
    out['hits'] = {name:(None if name=='closures' and status=='UNKNOWN' and count<cut else out[name]>=cut) for name,cut in LIMITS.items()}
    out['hits']['triangle_agreements'] = out['hits']['triangle_agreements'] and failures == 0
    out['joint'] = False if False in out['hits'].values() else None if None in out['hits'].values() else True
    return out

def score(p):
    s = scalar_values(p['S'],p['H'])
    s.update(structure(p['S'],p['H']))
    v = onset(p['S'])
    s.update({k:v[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']})
    s.update({k:p[k] for k in ['id','trial','book','language']})
    s['attempts'] = p['structural_attempts']
    s['rejections'] = p['rejections']
    s['guards'] = 0
    return s

def quantile(v,p):
    return sorted(v)[max(0,math.ceil(len(v)*p)-1)]

def summarize(rows, scalar_constants):
    n = len(rows)
    result = dict(n=n,scalars={},structure={})
    for name,value in {**scalar_constants,'S2':66,'E8':.227,'C6':32.5091324}.items():
        data = [r[name] for r in rows]
        assert None not in data
        lo,hi = quantile(data,.025),quantile(data,.975)
        result['scalars'][name] = dict(median=statistics.median(data),central95=[lo,hi],eye=value,inside=lo<=value<=hi,ranks=[math.ceil(.025*n),math.ceil(.975*n)])
    for name in LIMITS:
        hits = sum(r['hits'][name] is True for r in rows)
        unknown = sum(r['hits'][name] is None for r in rows)
        result['structure'][name] = dict(hits=hits,unknown=unknown,required=math.ceil(.1*n),pass_=hits>=math.ceil(.1*n))
    result['corner'] = sum(r['b']>=110.904 and r['S2']<=66 for r in rows)
    result['triple'] = sum(r['b']>=110.904 and r['S2']<=66 and r['C6']>=32.5091324 for r in rows)
    result['onset_corner'] = sum(r['b']>=110.904 and r['S2']<=66 and r['C6']>=32.5091324 and r['E8']<=.227 for r in rows)
    result['doubles'] = sum(r['doubles'] for r in rows)
    result['JOINT'] = all(result['scalars'][k]['inside'] for k in [*scalar_constants,'S2']) and all(v['pass_'] for v in result['structure'].values()) and result['doubles']==0
    result['pooled_lag_counts'] = [sum(r['bins'][i] for r in rows) for i in range(5)]
    result['pooled_lag_opportunities'] = [sum(sum(r['opportunities'][a:b]) for r in rows) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
    result['pooled_lag_rates'] = [a/b for a,b in zip(result['pooled_lag_counts'],result['pooled_lag_opportunities'])]
    return result

"""Step810 new expression: discordant position pairs, exhaustive intervals, union-find.
805 code/result were exposed. This is implementation separation, not outcome blinding.
"""
from itertools import combinations

def cuts(bodies):
    result=[]
    for j,b in enumerate(bodies):
        lengths=[]
        for a in bodies[:j]:
            mismatch=next((p for p in range(min(len(a),len(b))) if a[p]!=b[p]),min(len(a),len(b)))
            lengths.append(mismatch)
        result.append(max(lengths,default=0))
    return result

def intervals(bodies,L=24,R=3):
    c=cuts(bodies); windows=[]
    for i,j in combinations(range(len(bodies)),2):
        a,b=bodies[i],bodies[j]
        for d in range(-len(a),len(b)+1):
            lo=max(c[i],c[j]-d); hi=min(len(a),len(b)-d)
            # An interval is a partial bijection iff it contains no pair of
            # positions on which source equality and target equality disagree.
            last_bad={q:max((p for p in range(lo,q) if (a[p]==a[q])!=(b[p+d]==b[q+d])),default=lo-1) for q in range(lo,hi)}
            valid=set()
            for s in range(lo,hi):
                worst=lo-1
                for t in range(s+1,hi+1):
                    worst=max(worst,last_bad[t-1])
                    if worst<s: valid.add((s,t))
            for s,t in sorted(valid):
                if (s-1,t) in valid or (s,t+1) in valid: continue
                rel=set(zip(a[s:t],b[s+d:t+d]))
                if t-s>=L and t-s-len({x for x,y in rel})>=R and 4*sum(a[p]==b[p+d] for p in range(s,t))<=t-s:
                    windows.append([i,j,d,s,t,[list(x) for x in sorted(rel)]])
    return c,sorted(windows)

def graph(lengths,c,ws):
    pools={}
    for w in ws: pools.setdefault(tuple(w[:3]),[]).append(tuple(w[3:5]))
    unions=[]
    for key,spans in sorted(pools.items()):
        pending=set(spans)
        while pending:
            cluster={pending.pop()}
            while True:
                more={x for x in pending if any(max(x[0],y[0])<min(x[1],y[1]) for y in cluster)}
                if not more: break
                cluster|=more; pending-=more
            unions.append([*key,min(s for s,t in cluster),max(t for s,t in cluster)])
    edges=sorted({((w[0],p),(w[1],p+w[2])) for w in ws for p in range(w[3],w[4])})
    parent={v:v for edge in edges for v in edge}
    def find(x):
        while parent[x]!=x: x=parent[x]
        return x
    for x,y in edges: parent[find(x)]=find(y)
    groups={}
    for v in parent: groups.setdefault(find(v),[]).append(list(v))
    return dict(lengths=lengths,cuts=c,unions=sorted(unions),edges=[[list(x),list(y)] for x,y in edges],components=sorted(sorted(v) for v in groups.values()))

def walks(ws):
    # Both orientations, explicit reversal quotient, only distinct edge IDs.
    found={}
    for i,a in enumerate(ws):
        for j,b in enumerate(ws):
            if i==j or a[:3]!=b[:3]: continue
            shared=set(range(a[3],a[4]))&set(range(b[3],b[4]))
            if shared:
                u,v=sorted((i,j)); found[u,v]=[ws[u][:5],ws[v][:5],[min(shared),max(shared)+1]]
    return sorted(found.values())

def packet(bodies,L=24,R=3):
    c,w=intervals(bodies,L,R); g=graph(list(map(len,bodies)),c,w)
    return dict(bodies=bodies,windows=w,G=g,raw_closures=walks(w),merged_closures=walks(g['unions']),status='EXACT')

def histogram(bodies): return [[sum(v==label for v in body) for label in range(83)] for body in bodies]

def legal_pair(a,b):
    return len(a)==len(b)==2 and all(24<=len(v)<=136 and all(type(x)==int and 0<=x<=82 for x in v) and all(x!=y for x,y in zip(v,v[1:])) for v in a+b) and a[0]==b[0] and all(x[:24]==y[:24] for x,y in zip(a,b))

def counts(p):
    if p.get('status')!='EXACT' or any(k not in p for k in ('windows','G','raw_closures','merged_closures')): return dict(status='UNKNOWN' if p.get('status')!='AT_LEAST' else 'AT_LEAST')
    return dict(status='EXACT',raw=len(p['windows']),merged=len(p['G']['unions']),raw_closure=len(p['raw_closures']),merged_closure=len(p['merged_closures']),edges=len(p['G']['edges']),components=len(p['G']['components']))

def validate(p,reported,L=24,R=3,algebraic=False):
    assert reported==counts(p),'report count/status fault'
    if reported['status']!='EXACT': return
    if not algebraic: assert p==packet(p['bodies'],L,R),'interval/map/G/cut/closure fault'
    else:
        assert p['G']==graph(p['G']['lengths'],p['G']['cuts'],p['windows'])
        assert p['raw_closures']==walks(p['windows']) and p['merged_closures']==walks(p['G']['unions'])

def decision(a,b,require_native=True):
    if any(counts(x)['status']!='EXACT' for x in (a,b)): return 'INPUT_LIMITED/INCOMPLETE'
    if require_native and not legal_pair(a['bodies'],b['bodies']): return 'FAILED_CONTROL'
    if histogram(a['bodies'])!=histogram(b['bodies']): return 'FAILED_CONTROL'
    if a['G']!=b['G']: return 'FAILED_CONTROL'
    if [w[:5] for w in a['windows']]==[w[:5] for w in b['windows']]: return 'NO_WITNESS_IN_FROZEN_MENU'
    if len(a['raw_closures'])!=len(b['raw_closures']): return 'HISTOGRAM_LEGAL_COUNTEREXAMPLE'
    return 'WINDOW_ONLY_COUNTEREXAMPLE'

def stage_label(base,e):
    for flag,label in [('controls_pass','FAILED_CONTROL'),('control_order','CONTROL_ORDER_MISSED'),('inputs_complete','INPUT_LIMITED/INCOMPLETE'),('instrument_pass','INSTRUMENT_WEAK/PILOT_TOO_SLOW'),('menu_built','NOT_BUILT')]:
        if not e[flag]: return label
    if base in ('HISTOGRAM_LEGAL_COUNTEREXAMPLE','WINDOW_ONLY_COUNTEREXAMPLE') and not e['proof_complete']: return 'PROOF_PARTIAL'
    return base

"""Literal exhaustive interval implementation, written independently pre803."""
import json
from itertools import combinations

def cuts_of(bodies):
    out=[]
    for j,b in enumerate(bodies):
        best=0
        for a in bodies[:j]:
            p=0
            while p<min(len(a),len(b)) and a[p]==b[p]: p+=1
            best=max(best,p)
        out.append(best)
    return out

def add_ok(f,g,x,y):
    return (x not in f or f[x]==y) and (y not in g or g[y]==x)

def observe(bodies,L=24,R=3):
    cuts=cuts_of(bodies); windows=[]
    for i,j in combinations(range(len(bodies)),2):
        a,b=bodies[i],bodies[j]
        for d in range(-len(a),len(b)+1):
            lo=max(cuts[i],cuts[j]-d); hi=min(len(a),len(b)-d)
            for s in range(lo,hi):
                f={}; g={}; eq=0
                for t in range(s+1,hi+1):
                    x,y=a[t-1],b[t-1+d]
                    if not add_ok(f,g,x,y): break
                    f[x]=y; g[y]=x; eq+=x==y
                    if s>lo and add_ok(f,g,a[s-1],b[s-1+d]): continue
                    if t<hi and add_ok(f,g,a[t],b[t+d]): continue
                    n=t-s
                    if n>=L and n-len(f)>=R and 4*eq<=n:
                        windows.append([i,j,d,s,t,[[x,f[x]] for x in sorted(f)]])
    windows.sort()
    return package(bodies,cuts,windows)

def closures(windows):
    out=[]
    for u,v in combinations(windows,2):
        if u[:3]==v[:3] and max(u[3],v[3])<min(u[4],v[4]):
            out.append([u[:5],v[:5],[max(u[3],v[3]),min(u[4],v[4])]])
    return out

def graph(lengths,cuts,windows):
    groups={}; edges=set()
    for i,j,d,s,t,*_ in windows:
        groups.setdefault((i,j,d),[]).append((s,t))
        for p in range(s,t): edges.add(((i,p),(j,p+d)))
    unions=[]
    for key,spans in sorted(groups.items()):
        merged=[]
        for s,t in sorted(set(spans)):
            if merged and s<merged[-1][1]: merged[-1][1]=max(t,merged[-1][1])
            else: merged.append([s,t])
        unions.extend([*key,s,t] for s,t in merged)
    adj={}
    for a,b in edges:
        adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    components=[]; unseen=set(adj)
    while unseen:
        todo=[min(unseen)]; seen=set()
        while todo:
            a=todo.pop()
            if a in seen: continue
            seen.add(a); todo.extend(adj[a]-seen)
        unseen-=seen; components.append([list(v) for v in sorted(seen)])
    return dict(lengths=lengths,cuts=cuts,unions=unions,
                edges=[[list(a),list(b)] for a,b in sorted(edges)],
                components=sorted(components))

def package(bodies,cuts,windows):
    G=graph(list(map(len,bodies)),cuts,windows)
    return dict(bodies=bodies,windows=windows,G=G,raw_closures=closures(windows),
                merged_closures=closures(G['unions']),status='EXACT')

def counts(packet):
    if packet.get('status')!='EXACT':
        return dict(status='AT_LEAST' if packet.get('status')=='AT_LEAST' else 'UNKNOWN')
    keys=('windows','G','raw_closures','merged_closures')
    if any(k not in packet for k in keys): return dict(status='UNKNOWN')
    return dict(status='EXACT',raw=len(packet['windows']),merged=len(packet['G']['unions']),
                raw_closure=len(packet['raw_closures']),merged_closure=len(packet['merged_closures']),
                edges=len(packet['G']['edges']),components=len(packet['G']['components']))

def decision(a,b):
    if counts(a)['status']!='EXACT' or counts(b)['status']!='EXACT': return 'UNKNOWN'
    if a['G']!=b['G']: return 'GRAPH_CHANGED'
    if a['windows']!=b['windows'] and len(a['raw_closures'])!=len(b['raw_closures']): return 'SPLIT_FIXED_G'
    return 'NO_SWITCH'

def render(packet):
    return '\n'.join(f'{k}\t{v}' for k,v in sorted(counts(packet).items()))+'\n'

def parse(text):
    out={}
    for line in text.splitlines():
        k,v=line.split('\t')
        if k in out: raise ValueError('duplicate field')
        out[k]=v if k=='status' else int(v)
    return out

def canonical(value): return json.dumps(value,sort_keys=True,separators=(',',':'))

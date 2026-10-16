#!/usr/bin/env python3
"""83: enumerate all automorphisms of the pure cubic83-state host graph."""
from datetime import datetime,timezone
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/cubic_host_symmetry_20261016'
DEADLINE=datetime(2026,10,16,15,30,tzinfo=timezone.utc)

def sha(raw): return hashlib.sha256(raw).hexdigest()
def save(name,value):
    path=OUT/name; assert not path.exists(),path
    path.write_bytes((json.dumps(value,indent=2)+'\n').encode())
def host(n=83):
    assert n==83
    shifts=set(range(n))-{(x-pow(x,3,n))%n for x in range(n)}; assert len(shifts)==28
    return [[(y-pow(x,3,n))%n in shifts for y in range(n)] for x in range(n)],sorted(shifts)
def canon(keys):
    unique={key:i for i,key in enumerate(sorted(set(keys)))}
    return [unique[key] for key in keys]
def refine(graph):
    n=len(graph)
    colors=canon([(sum(graph[x][y] and graph[y][x] for y in range(n)),) for x in range(n)])
    history=[{'colors':len(set(colors))}]
    while True:
        k=len(set(colors)); keys=[]
        for x in range(n):
            outgoing=[0]*k; incoming=[0]*k; mutual=[0]*k
            for y in range(n):
                outgoing[colors[y]]+=graph[x][y]; incoming[colors[y]]+=graph[y][x]
                mutual[colors[y]]+=graph[x][y] and graph[y][x]
            keys.append((colors[x],tuple(outgoing),tuple(incoming),tuple(mutual)))
        new=canon(keys); history.append({'colors':len(set(new))})
        if len(set(new))==k: return new,history
        colors=new
def bits(mask):
    while mask:
        low=mask&-mask; yield low.bit_length()-1; mask-=low
def automorphisms(graph,node_cap=100000,seconds=60):
    n=len(graph); full=(1<<n)-1; colors,history=refine(graph)
    outgoing=[sum(1<<y for y in range(n) if graph[x][y]) for x in range(n)]
    incoming=[sum(1<<y for y in range(n) if graph[y][x]) for x in range(n)]
    domains=[sum(1<<y for y in range(n) if colors[y]==colors[x]) for x in range(n)]
    nodes=0; capped=False; began=time.monotonic(); solutions=[]
    def propagate(domains):
        assigned={}; used=0
        while True:
            candidates=[x for x,d in enumerate(domains) if d.bit_count()==1 and x not in assigned]
            if not candidates: break
            for x in candidates:
                target=domains[x].bit_length()-1
                if used&(1<<target): return False
                assigned[x]=target; used|=1<<target
                for y in range(n):
                    if y==x: continue
                    mask=full^(1<<target)
                    mask&=outgoing[target] if graph[x][y] else full^outgoing[target]
                    mask&=incoming[target] if graph[y][x] else full^incoming[target]
                    domains[y]&=mask
                    if not domains[y]: return False
            union=0
            for d in domains: union|=d
            if union.bit_count()<n: return False
        return True
    def search(domains):
        nonlocal nodes,capped
        if nodes>=node_cap or time.monotonic()-began>=seconds:
            capped=True; return
        nodes+=1
        if not propagate(domains): return
        possible=[x for x,d in enumerate(domains) if d.bit_count()>1]
        if not possible:
            image=[d.bit_length()-1 for d in domains]
            assert len(set(image))==n
            assert all(graph[x][y]==graph[image[x]][image[y]] for x in range(n) for y in range(n))
            solutions.append(image); return
        x=min(possible,key=lambda x:(domains[x].bit_count(),x))
        for value in bits(domains[x]):
            changed=domains.copy(); changed[x]=1<<value; search(changed)
            if capped: return
    search(domains)
    return {'status':'CAPPED_UNDETERMINED' if capped else 'COMPLETE','nodes':nodes,
            'elapsed_seconds':time.monotonic()-began,'refinement':history,'colors':colors,
            'automorphisms':solutions}
def brute(graph):
    n=len(graph)
    return {p for p in itertools.permutations(range(n))
            if all(graph[x][y]==graph[p[x]][p[y]] for x in range(n) for y in range(n))}
def controls():
    cases=0; nodes=0
    for mask in range(64):
        graph=[[False]*3 for _ in range(3)]; pairs=[(i,j) for i in range(3) for j in range(3) if i!=j]
        for k,(i,j) in enumerate(pairs): graph[i][j]=bool(mask&(1<<k))
        result=automorphisms(graph); assert result['status']=='COMPLETE'
        assert {tuple(p) for p in result['automorphisms']}==brute(graph); cases+=1; nodes+=result['nodes']
    rng=random.Random(83991)
    for _ in range(16):
        graph=[[i!=j and bool(rng.randrange(2)) for j in range(4)] for i in range(4)]
        result=automorphisms(graph); assert result['status']=='COMPLETE'
        assert {tuple(p) for p in result['automorphisms']}==brute(graph); cases+=1; nodes+=result['nodes']
    known=[]
    for name,graph,count in [
        ('directedC5',[[(j-i)%5==1 for j in range(5)] for i in range(5)],5),
        ('undirectedC5',[[(j-i)%5 in (1,4) for j in range(5)] for i in range(5)],10),
        ('empty4',[[False]*4 for _ in range(4)],24)]:
        result=automorphisms(graph); assert result['status']=='COMPLETE' and len(result['automorphisms'])==count
        assert {tuple(p) for p in result['automorphisms']}==brute(graph)
        known.append({'name':name,'automorphisms':count,'nodes':result['nodes']})
    cap=automorphisms([[False]*10 for _ in range(10)],node_cap=10)
    assert cap['status']=='CAPPED_UNDETERMINED' and cap['nodes']==10
    return {'status':'PASS','timestamp':datetime.now(timezone.utc).isoformat(),'brute_compared_graphs':cases,
            'brute_search_nodes':nodes,'known_graphs':known,'cap_toy_status':cap['status'],
            'Eye_payload_accesses':0,'planted_recovery_credit':0}

def main():
    assert datetime.now(timezone.utc)<DEADLINE
    assert not OUT.exists(); (OUT/'generated').mkdir(parents=True)
    raw=Path(__file__).read_bytes(); (OUT/'generated/EXECUTED_SOURCE.py').write_bytes(raw)
    save('CONTROL.json',controls()); graph,shifts=host()
    result=automorphisms(graph); expected={tuple(range(83)),tuple((-x)%83 for x in range(83))}
    only_sign=result['status']=='COMPLETE' and {tuple(p) for p in result['automorphisms']}==expected
    save('HOST_ENUMERATION.json',result)
    save('RESULT.json',{'status':'ONLY_IDENTITY_AND_NEGATION' if only_sign else 'NO_SIGN_ONLY_GATE_AUTHORIZATION',
                        'timestamp':datetime.now(timezone.utc).isoformat(),'source_SHA256':sha(raw),
                        'vertices':83,'directed_edges':sum(sum(r) for r in graph),'allowed_shifts':shifts,
                        'enumeration_status':result['status'],'nodes':result['nodes'],
                        'automorphism_count':len(result['automorphisms']),'fresh_planted_keys_recovered':0,
                        'Eye_payload_accesses':0,'SIGNAL':False,
                        'actual_fitted_recovery_authorized':False})
    print((OUT/'RESULT.json').read_text())
if __name__=='__main__': main()

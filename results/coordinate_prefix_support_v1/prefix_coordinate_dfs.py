"""Synthetic-only exact prefix DFS for unknown body order and per-body axes."""
from __future__ import annotations
import itertools, time

AXES = tuple(itertools.permutations(range(3)))

def transform(body, axis):
    return [tuple(row[i] for i in axis) for row in body]

def flatten(tokens):
    return [d for token in tokens for d in token]

def decode_all(digits, width):
    n = len(digits) // 3
    out = []
    for g in range(0, 3*n, 3*width):
        if g + 3*width > 3*n: break
        for j in range(width):
            out.append(digits[g+j]*25 + digits[g+width+j]*5 + digits[g+2*width+j])
    return out

def search(bodies, width, cap, node_cap=100000, time_cap=30.0):
    n = sum(map(len, bodies)); triples=[]
    for g in range(0, 3*n, 3*width):
        if g+3*width > 3*n: break
        for j in range(width): triples.append((g+j,g+width+j,g+2*width+j))
    variants = [[flatten(transform(b, a)) for a in AXES] for b in bodies]
    stats={"nodes":0,"pruned":0,"terminals":0,"max_depth":0}
    deadline=time.monotonic()+time_cap; exhausted=True; witness=None; stop=""
    digits=[]; order=[]; axes=[]
    def dfs(mask, cursor, support):
        nonlocal exhausted,witness,stop
        if witness is not None or not exhausted: return
        stats["max_depth"] = max(stats["max_depth"],len(order))
        if mask == (1<<len(bodies))-1:
            stats["terminals"] += 1
            witness={"order":order.copy(),"axes":axes.copy(),"support":sorted(support)}
            return
        for bi in range(len(bodies)):
            if mask>>bi&1: continue
            for ai, seq in enumerate(variants[bi]):
                if stats["nodes"] >= node_cap:
                    exhausted=False; stop="node_cap"; return
                if time.monotonic() >= deadline:
                    exhausted=False; stop="time_cap"; return
                stats["nodes"] += 1
                oldlen=len(digits); digits.extend(seq); order.append(bi); axes.append(ai)
                c=cursor; s=support.copy(); too_big=False
                while c<len(triples) and triples[c][2] < len(digits):
                    q0,q1,q2=triples[c]
                    s.add(digits[q0]*25+digits[q1]*5+digits[q2]); c+=1
                    if len(s)>cap:
                        too_big=True; break
                if too_big: stats["pruned"] += 1
                else: dfs(mask|1<<bi,c,s)
                del digits[oldlen:]; order.pop(); axes.pop()
                if witness is not None or not exhausted: return
    t=time.monotonic(); dfs(0,0,set()); elapsed=time.monotonic()-t
    status="FULL_COORDINATE_WITNESS" if witness else ("EXCLUDED_UNDER_CAP" if exhausted else "CAPPED_UNKNOWN")
    return {"status":status,"witness":witness,"stats":stats,"elapsed_seconds":elapsed,"stop_reason":stop,"complete_outputs":len(triples)}

def literal_bruteforce(bodies,width,cap):
    best=126; bestpath=None
    for order in itertools.permutations(range(len(bodies))):
        for ax in itertools.product(range(6),repeat=len(bodies)):
            d=[]
            for b,a in zip(order,ax): d.extend(flatten(transform(bodies[b],AXES[a])))
            # Deliberately separate literal block/coordinate loops from the cached DFS.
            u=set()
            for block in range(len(d)//(3*width)):
                start=3*width*block
                if start+3*width>len(d): break
                for col in range(width):
                    u.add(25*d[start+col]+5*d[start+width+col]+d[start+2*width+col])
            if len(u)<best: best,bestpath=len(u),(order,ax,sorted(u))
    return best,bestpath,best<=cap

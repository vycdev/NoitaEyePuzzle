"""Two-ended exact DFS for synthetic large-block coordinate feasibility."""
from __future__ import annotations
from itertools import permutations
import time

AXES=tuple(permutations(range(3)))
SIDE_SCHEDULE=("L","R","L","R","L","R","L","R")
DOMAIN={}
for a in range(-1,5):
    for b in range(-1,5):
        for c in range(-1,5):
            bits=0
            for value in range(125):
                ds=(value//25,(value//5)%5,value%5)
                if all(want<0 or want==got for want,got in zip((a,b,c),ds)):
                    bits|=1<<value
            DOMAIN[(a,b,c)]=bits

def transform(body,axis):
    return [tuple(token[i] for i in axis) for token in body]

def flat(tokens): return [digit for token in tokens for digit in token]

def literal_decode(digits,width):
    total=len(digits); out=[]
    for g in range(0,total,3*width):
        if g+3*width>total: break
        for j in range(width): out.append(25*digits[g+j]+5*digits[g+width+j]+digits[g+2*width+j])
    return out

def domain_lower_bound(triples,digits,left,right,decoded,mandatory):
    """Safe support lower bound: mandatory labels plus disjoint unresolved domains."""
    unique=set()
    for ti,(q0,q1,q2) in enumerate(triples):
        if decoded>>ti&1: continue
        pattern=tuple(digits[q] if q<left or q>=right else -1 for q in (q0,q1,q2))
        full_domain=DOMAIN[pattern]
        if full_domain&mandatory: continue
        residual=full_domain&~mandatory
        if residual: unique.add(residual)
    packed=0; occupied=0
    for domain in sorted(unique,key=int.bit_count):
        if domain&occupied==0:
            occupied|=domain; packed+=1
    return mandatory.bit_count()+packed

def search(bodies,width,cap=30,node_cap=100000,time_cap=30.0,enumerate_all=False):
    token_count=sum(map(len,bodies)); total=3*token_count
    triples=[]
    for g in range(0,total,3*width):
        if g+3*width>total: break
        for j in range(width): triples.append((g+j,g+width+j,g+2*width+j))
    variants=[[flat(transform(body,axis)) for axis in AXES] for body in bodies]
    digits=[-1]*total; axis_by_body=[-1]*len(bodies)
    left_path=[]; right_path=[]
    stats={"nodes":0,"pruned":0,"domain_pruned":0,"terminals":0,"max_depth":0,"triples_decoded":0}
    minimum=126; witness=None; exhaustive=True; stop_reason=""
    deadline=time.monotonic()+time_cap; allmask=(1<<len(bodies))-1; fulltrip=(1<<len(triples))-1

    def visit(used,left,right,decoded,support):
        nonlocal witness,exhaustive,stop_reason,minimum
        if witness is not None and not enumerate_all: return
        if not exhaustive: return
        depth=len(left_path)+len(right_path); stats["max_depth"]=max(stats["max_depth"],depth)
        if used==allmask:
            stats["terminals"]+=1
            if left!=right or decoded!=fulltrip: raise AssertionError("terminal coverage invariant")
            size=support.bit_count(); minimum=min(minimum,size)
            if size<=cap and witness is None:
                order=left_path+list(reversed(right_path))
                witness={"order":order,"axes_by_body":axis_by_body.copy(),"support":[v for v in range(125) if support>>v&1]}
            return
        side=SIDE_SCHEDULE[depth]
        for bi in range(len(bodies)):
            if used>>bi&1: continue
            for ai,seq in enumerate(variants[bi]):
                if stats["nodes"]>=node_cap:
                    exhaustive=False; stop_reason="node_cap"; return
                if time.monotonic()>=deadline:
                    exhaustive=False; stop_reason="time_cap"; return
                stats["nodes"]+=1; axis_by_body[bi]=ai
                if side=="L":
                    nl=left+len(seq); nr=right; start=left; left_path.append(bi)
                else:
                    nl=left; nr=right-len(seq); start=nr; right_path.append(bi)
                if nl>nr: raise AssertionError("assigned intervals overlap")
                digits[start:start+len(seq)]=seq
                dec=decoded; sup=support; too_big=False; new_count=0
                for ti,(q0,q1,q2) in enumerate(triples):
                    bit=1<<ti
                    if dec&bit: continue
                    if ((q0<nl or q0>=nr) and (q1<nl or q1>=nr) and (q2<nl or q2>=nr)):
                        value=25*digits[q0]+5*digits[q1]+digits[q2]
                        dec|=bit; sup|=1<<value; new_count+=1
                        if sup.bit_count()>cap:
                            too_big=True; break
                stats["triples_decoded"]+=new_count
                if too_big: stats["pruned"]+=1
                elif domain_lower_bound(triples,digits,nl,nr,dec,sup)>cap:
                    stats["pruned"]+=1; stats["domain_pruned"]+=1
                else: visit(used|1<<bi,nl,nr,dec,sup)
                digits[start:start+len(seq)]=[-1]*len(seq)
                axis_by_body[bi]=-1
                if side=="L": left_path.pop()
                else: right_path.pop()
                if (witness is not None and not enumerate_all) or not exhaustive: return
    start=time.monotonic(); visit(0,0,total,0,0); elapsed=time.monotonic()-start
    status="FULL_COORDINATE_WITNESS" if witness else ("EXCLUDED_UNDER_CAP" if exhaustive else "CAPPED_UNKNOWN")
    return {"status":status,"witness":witness,"stats":stats,"elapsed_seconds":elapsed,"stop_reason":stop_reason,
            "complete_outputs":len(triples),"minimum_support_seen":None if minimum==126 else minimum,
            "exhaustive":exhaustive}

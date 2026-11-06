"""Exact lazy SAT over all bijective83glyph namings, with physical deck conflicts.

Every SAT assignment is a complete unknown initial naming. An independently
replayed illegal prefix contributes a necessary nogood. No heuristic rejection
or prose score removes a legal puzzle key. Exhausted SAT is a finite UNSAT
certificate; caps are unresolved. All mechanical settings are enumerated.
"""
from rj1130_engine import *
import ctypes
from pysat.solvers import Minisat22
from pysat.card import CardEnc,EncType

def native():
    fn=ctypes.CDLL(str(G/'free_oracle.dylib')).oracle1130
    fn.argtypes=[ctypes.c_int]*3+[ctypes.POINTER(ctypes.c_int)]*6+[ctypes.c_int]*2;fn.restype=ctypes.c_int
    return fn

def literal_free(m,k,naming,ct,n=83,A=27):
    """Independent PUSH simulation; naming lists glyph-at-origin."""
    inv=[0]*n
    for o,g in enumerate(naming):inv[g]=o
    pull=actions(m,k,n,A);push=[]
    for row in pull:
        p=[0]*n
        for dest,origin in enumerate(row):p[origin]=dest
        push.append(p)
    out=[]
    for row in ct:
        pos=list(inv);text=[]
        for g in row:
            a=pos[g]
            if a>=A:return None
            text.append(a);pos=[push[a][x]for x in pos]
        out.append(text)
    return out

def literal_free_legal(m,k,naming,ct,n=83,A=27):
    """Physical legality only; never collect or emit an Eye plaintext."""
    pos0=[0]*n
    for origin,g in enumerate(naming):pos0[g]=origin
    push=[]
    for u in actions(m,k,n,A):
        q=[0]*n
        for dest,src in enumerate(u):q[src]=dest
        push.append(q)
    for row in ct:
        pos=list(pos0)
        for g in row:
            a=pos[g]
            if a>=A:return False
            pos=[push[a][x]for x in pos]
    return True

def literal_nogood(m,k,ct,body,depth,fixed,n=83,A=27,node_cap=100000):
    # Independent direct glyph-at-site branch enumeration for clause controls.
    U=actions(m,k,n,A);origin_of=dict(fixed);used=set(origin_of.values());nodes=0
    def walk(t,deck,assignment,occupied):
        nonlocal nodes
        nodes+=1
        if nodes>node_cap:return None
        if t==depth+1:return True
        g=ct[body][t];opts=[a for a in range(A)if deck[a]==assignment[g]]if g in assignment else[a for a in range(A)if deck[a]not in occupied]
        for a in opts:
            x=deck[a];ass=assignment|{g:x};new=[deck[q]for q in U[a]];ok=walk(t+1,new,ass,occupied|{x})
            if ok is not False:return ok
        return False
    return walk(0,list(range(n)),origin_of,used),nodes

def enumerate_free(m,ct,label,cap=600,n=83,A=27,verify_clauses=False):
    start=time.monotonic();fn=native();N=len(ct);lengths=(ctypes.c_int*N)(*map(len,ct));flat=(ctypes.c_int*sum(map(len,ct)))(*sum(ct,[]));depth=(ctypes.c_int*N)();clauses=(ctypes.c_int*(N*n))();witnesses=[];settings=[];allgood=True;lastlog=start;totalcandidates=0;checked_clauses=0
    for k in range(4):
        deadline=start+cap*(k+1)/4;top=n*n;cnf=[]
        for group in [[g*n+s+1 for s in range(n)]for g in range(n)]+[[g*n+s+1 for g in range(n)]for s in range(n)]:
            enc=CardEnc.equals(group,bound=1,top_id=top,encoding=EncType.seqcounter);top=enc.nv;cnf.extend(enc.clauses)
        # At reset each first observed glyph is at a reader; these are theorems,
        # not supplied key facts or source constraints.
        for row in ct:
            if row:cnf.extend([[-(row[0]*n+s+1)]for s in range(A,n)])
        acts=(ctypes.c_int*(A*n))(*sum((list(u)for u in actions(m,k,n,A)),[]));seen=set();candidates=0;learned=0;best=0;done=False;tick=time.monotonic();partial_certificate=[]
        with Minisat22(bootstrap_with=cnf,use_timer=True)as sat:
            while time.monotonic()<deadline:
                sat.conf_budget(10000);state=sat.solve_limited()
                if state is None:continue
                if state is False:done=True;break
                model=sat.get_model();mapping=[-1]*n
                for lit in model:
                    if 1<=lit<=n*n:g,s=divmod(lit-1,n);mapping[g]=s
                assert sorted(mapping)==list(range(n));arr=(ctypes.c_int*n)(*mapping);bad=fn(n,A,N,lengths,flat,acts,arr,depth,clauses,1,2000);candidates+=1;totalcandidates+=1;best=max(best,min(depth))
                if not bad:
                    naming=[0]*n
                    for g,s in enumerate(mapping):naming[s]=g
                    if label.startswith('free_Eye'):
                        assert literal_free_legal(m,k,naming,ct,n,A)
                        witnesses.append(dict(mechanical=k,naming=naming))
                    else:
                        text=literal_free(m,k,naming,ct,n,A);assert text is not None
                        witnesses.append(dict(mechanical=k,naming=naming,text=text))
                    sat.add_clause([-(g*n+mapping[g]+1)for g in range(n)])
                else:
                    for b in range(N):
                        if depth[b]==len(ct[b]):continue
                        fixed=[(g,mapping[g])for g in range(n)if clauses[b*n+g]];cl=tuple(-(g*n+s+1)for g,s in fixed)
                        if cl in seen:continue
                        seen.add(cl)
                        if verify_clauses:
                            valid,nodes=literal_nogood(m,k,ct,b,depth[b],fixed,n,A);assert valid is False;checked_clauses+=1
                        sat.add_clause(list(cl));learned+=1
                        # Compact proof trace stays ignored; FULL completion can
                        # regenerate every necessary nogood and solver UNSAT.
                        partial_certificate.append([b,int(depth[b]),fixed])
                now=time.monotonic()
                if now-lastlog>=10:
                    write(G/f'outputs/{label}.progress.json',dict(model=m,label=label,k=k,seconds=now-start,candidates=totalcandidates,learned_current=learned,deepest_shortest_body=best,witnesses=len(witnesses)));lastlog=now
            stats=sat.accum_stats()
        proof=G/f'outputs/{label}_k{k}.nogoods.json';write(proof,partial_certificate)
        settings.append(dict(mechanical=k,status='COMPLETE'if done else'CAPPED',candidates=candidates,learned=learned,deepest_shortest_body=best,seconds=time.monotonic()-tick,stats=stats,nogoods=pin(proof),learned_clauses_independently_replayed=verify_clauses))
        allgood&=done
    obj=dict(status='COMPLETE'if allgood else'CAPPED',model=m,keys=len(witnesses),key_count_kind='exact'if allgood else'lower_bound',witnesses=witnesses,settings=settings,seconds=time.monotonic()-start,cap=cap,tested_candidates=totalcandidates,verified_clauses=checked_clauses)
    write(G/f'outputs/{label}.json',obj);return obj

def cli():
    m,inp,label,cap=sys.argv[1:];ct=read(inp)['ciphertext'];o=enumerate_free(m,ct,label,float(cap));print(json.dumps(dict(status=o['status'],keys=o['keys'],seconds=o['seconds'],tested_candidates=o['tested_candidates'])),flush=True)
if __name__=='__main__':cli()

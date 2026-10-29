"""Known-key finite checks and an assumption-core audit of word realization."""
from common import *
from itertools import permutations,combinations
import z3
from validate import physical

def canonical(S):
    named={};out=[]
    for s in S:
        row=[]
        for x in s:
            if x not in named:named[x]=len(named)
            row.append(named[x])
        out.append(row)
    return out

def build(pt,S,N,A,track=False):
    solver=z3.Solver();solver.set(threads=1,random_seed=256000002)
    colors=sorted(set(x for row in S for x in row))
    V=[z3.Function(f'V{a}',z3.IntSort(),z3.IntSort()) for a in range(A)]
    for a in range(A):
        row=[V[a](i) for i in range(N)]
        solver.add(z3.Distinct(row))
        for x in row:solver.add(x>=0,x<N)
        solver.add(V[a](a)>=A)
    initial={c:z3.Int(f'init{c}') for c in colors}
    solver.add(z3.Distinct(list(initial.values())))
    for x in initial.values():solver.add(x>=0,x<N)
    terms={};tags=[];obs=[]
    for body,(word,out) in enumerate(zip(pt,S)):
        for c in colors:
            last=max((t for t,x in enumerate(out) if x==c),default=-1)
            pos=initial[c];prefix=()
            for t in range(last+1):
                if out[t]==c:
                    eq=pos==word[t]
                    if track:
                        tag=z3.Bool(f'o{len(tags)}');tags.append(tag)
                        solver.add(z3.Implies(tag,eq))
                        obs.append(dict(body=body,t=t,color=c,reader=word[t]))
                    else:solver.add(eq)
                if t==last:break
                prefix=prefix+(word[t],);key=c,prefix
                if key not in terms:
                    x=z3.Int(f'p{len(terms)}')
                    solver.add(x==V[word[t]](pos),x>=0,x<N);terms[key]=x
                pos=terms[key]
    return solver,V,initial,tags,obs

def main():
    clock('Stage2 realization independent audit before')
    # Exhaust the entire collision-pattern space at N4 for all binary
    # three-tick source pairs with a shared first0 and a fork at tick1.
    def rgs(prefix=(0,)):
        if len(prefix)==6:
            yield [list(prefix[:3]),list(prefix[3:])];return
        for c in range(min(3,max(prefix)+1)+1):yield from rgs(prefix+(c,))
    candidates=[S for S in rgs() if S[0][0]==S[1][0] and S[0][1]!=S[1][1]
                and all(x!=y for row in S for x,y in zip(row,row[1:]))]
    ps=list(permutations(range(4)))
    keys=[dict(deck=list(range(4)),read=[0,1],actions=[list(u),list(v)])
          for u in ps if all(u[x]!=0 for x in (0,1))
          for v in ps if all(v[x]!=1 for x in (0,1))]
    checks=0;sat_checks=0;unsat_checks=0
    for a in range(2):
        for x in range(2):
            for y in range(2):
                source=[[0,a,x],[0,1-a,y]]
                patterns={json.dumps(canonical(physical(k,source))) for k in keys}
                for S in candidates:
                    s,*_=build(source,S,4,2);res=s.check()
                    expected=json.dumps(S) in patterns
                    assert (res==z3.sat)==expected and res!=z3.unknown
                    checks+=1;sat_checks+=expected;unsat_checks+=not expected
    # Full-size supplied true-key control with coordinate-reader gauge.
    q=json.loads((GEN/'inputs.jsonl').read_text().splitlines()[0]);key=q['key']
    S=physical(key,q['pt']);A=len(key['read']);N=83
    s,V,initial,_,_=build(q['pt'],S,N,A)
    old_sites=key['read']+[i for i in range(N) if i not in key['read']]
    phi_inv=[old_sites.index(i) for i in range(N)]
    for a in range(A):
        u=key['actions'][a];v=[u.index(i) for i in range(N)]
        for i in range(N):s.add(V[a](i)==phi_inv[v[old_sites[i]]])
    for c,x in initial.items():s.add(x==phi_inv[key['deck'].index(c)])
    s.set(timeout=60000)
    assert s.check()==z3.sat
    # Narrow core for the relaxed word. The transition/permutation constraints
    # remain unchanged; only emitted-color observations are assumptions.
    witness=json.loads((GEN/'relaxation_words.json').read_text())
    s,V,initial,tags,obs=build(q['pt'],witness,83,A,True)
    s.set(timeout=60000)
    assert s.check(*tags)==z3.unsat
    active=list(s.unsat_core())
    before=len(active)
    for tag in list(active)[:16]:
        trial=[x for x in active if not x.eq(tag)]
        if s.check(*trial)==z3.unsat:active=trial
    assert s.check(*active)==z3.unsat
    ids=[int(str(x)[1:]) for x in active]
    # Keep exact source prefixes needed by this small counterexample in bulk.
    core=[obs[i] for i in ids]
    dump('REALIZATION_AUDIT.json',dict(status='PASS',tiny_legal_keys_exhausted=len(keys),
        tiny_sources_exhausted=8,all_collision_patterns_checked=checks,
        tiny_SAT=sat_checks,tiny_UNSAT=unsat_checks,tiny_disagreements=0,
        full_size_true_key_control='SAT',full_size_control_characters=sum(map(len,q['pt'])),
        relaxed_witness='UNSAT',core_before=before,core_after=len(core),core=core,
        qualification='UNSAT refutes only this output pattern on this supplied source, not all late-return words or key laws'))
    clock('Stage2 realization independent audit checkpoint PASS')

if __name__=='__main__':main()

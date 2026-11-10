"""SWAPCEGAR: exact lazy simulation clauses for synthetic shared-shuffle puzzles.

For a fixed B, an endpoint is a backward walk through T_letter then B.
A miss fixes each tested non-support cell to false. If a support is hit, fixing
both of its true cells fixes the entire swap: at most two support cells may be
true. These literals keep the same walk and endpoint, by induction over steps.
Their negation is therefore a necessary clause for any key matching that output.
Supplied swaps contribute no literals. All misses from a round are batched.
No first-divergence or forced-partner strengthening is used.
"""
from bs1258_model import *
from bs1258_replay import endpoint_equations, replay
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


def legal_support(row):
    support=tuple(i for i,v in enumerate(row) if i!=v)
    assert len(support) in (0,2)
    assert sorted(row)==list(range(len(row)))
    return support


def support_rows(supports,n):
    rows=[]
    for ss in supports:
        assert len(ss) in (0,2)
        row=list(range(n))
        if ss:
            x,y=ss; row[x]=y; row[y]=x
        rows.append(row)
    return rows


def simulate(p,B,T,unknown):
    """Return exact emissions, and one sound clause per mismatched emission.

    Whole-support restriction is represented by its two true cells; cardinality
    forces all remaining cells false. Non-hit letters retain every queried false
    cell. Duplicate tested cells are removed. Empty clauses prove contradiction.
    """
    n=p['n'];unknown=set(unknown);out=[];clauses=[];locations=[]
    supports=[legal_support(r) for r in T]
    rs=readers(n,p['a']);initial=inv(p['q'])
    for b,(row,ct) in enumerate(zip(p['crib'],p['ciphertext'])):
        deck=initial[:];emitted=[]
        for t,z in enumerate(row):
            got=deck[rs[z]];emitted.append(got)
            if got!=ct[t]:
                visited={};hit=set();v=rs[z]
                for a in reversed(row[:t]):
                    if a in unknown:
                        if T[a][v]!=v:hit.add(a)
                        else:visited.setdefault(a,set()).add(v)
                    v=B[T[a][v]]
                assert initial[v]==got
                clause=[]
                for a in sorted(set(visited)|hit):
                    if a in hit:clause.extend(-(1+a*n+x) for x in supports[a])
                    else:clause.extend(1+a*n+x for x in sorted(visited[a]))
                clauses.append(clause);locations.append((b,t))
            deck=[deck[v] for v in (B[T[z][x]] for x in range(n))]
        out.append(emitted)
    return out,clauses,locations


class SwapCEGAR:
    def __init__(self,p,B,fixed=None):
        assert p['s']==2 and B is not None,'B-supplied s2 implementation'
        self.p=p;self.B=B;self.n=p['n'];self.a=p['a']
        assert sorted(B)==list(range(self.n))
        self.fixed=fixed if fixed is not None else [None]*self.a
        self.unknown=[a for a,r in enumerate(self.fixed) if r is None]
        self.solver=Solver(name='g4');top=self.n*self.a
        self.base_clauses=0
        for a in self.unknown:
            lits=[1+a*self.n+x for x in range(self.n)]
            enc=CardEnc.atmost(lits=lits,bound=2,top_id=top,encoding=EncType.seqcounter)
            top=enc.nv
            for c in enc.clauses:self.solver.add_clause(c)
            # At most two and never exactly one = exactly zero or exactly two.
            for x in lits:self.solver.add_clause([-x]+[y for y in lits if y!=x])
            self.base_clauses+=len(enc.clauses)+len(lits)
        for row in self.fixed:
            if row is not None:legal_support(row)
        self.rounds=0;self.nogoods=0;self.literal_count=0
        self.lengths=collections.Counter();self.miss_t=collections.Counter()
        self.round_history=[];self.best_matches=0;self.best_prefix=0
        self.sat_seconds=0.;self.sim_seconds=0.;self.add_seconds=0.
        self.solutions=[]
        self.duplicates=0;self.blocked_solutions=0

    def close(self):self.solver.delete()

    def stats(self,status,start):
        return dict(status=status,valid=bool(self.solutions),seconds=time.monotonic()-start,
                    rounds=self.rounds,nogoods=self.nogoods,mean_nogood_length=self.literal_count/max(1,self.nogoods),
                    nogood_length_histogram=dict(self.lengths),mismatches_by_t=dict(self.miss_t),
                    duplicate_nogoods=self.duplicates,base_clauses=self.base_clauses,
                    best_matched_emissions=self.best_matches,best_prefix_equations=self.best_prefix,
                    sat_seconds=self.sat_seconds,simulation_seconds=self.sim_seconds,add_seconds=self.add_seconds,
                    sat_statistics=self.solver.accum_stats(),solution_count=len(self.solutions),
                    blocked_solutions=self.blocked_solutions,round_history=self.round_history)

    def run(self,seconds,enumerate_all=False,progress=None,preferred=None):
        start=time.monotonic();status='CAPPED';deadline=start+max(.01,seconds)
        preferred=list(preferred or []);released=[]
        while time.monotonic()<deadline:
            tick=time.monotonic()
            # Limited CDCL calls let the single main thread enforce the budget.
            self.solver.conf_budget(10000)
            assumptions=[(1+a*self.n+x) if x in ss else -(1+a*self.n+x) for a,ss in preferred for x in range(self.n)]
            sat=self.solver.solve_limited(assumptions=assumptions,expect_interrupt=False)
            self.sat_seconds+=time.monotonic()-tick
            if sat is None:continue
            if not sat and preferred:
                idx=len(preferred)-1
                released.append(preferred.pop(idx)[0]);continue
            if not sat:
                status='ENUMERATED' if self.solutions else 'UNSAT';break
            positive={x for x in self.solver.get_model() if x>0}
            supports=[None]*self.a
            for a,row in enumerate(self.fixed):
                supports[a]=legal_support(row) if row is not None else tuple(x for x in range(self.n) if 1+a*self.n+x in positive)
            T=support_rows(supports,self.n)
            tick=time.monotonic();out,clauses,loc=simulate(self.p,self.B,T,self.unknown)
            self.sim_seconds+=time.monotonic()-tick;self.rounds+=1
            misses=len(clauses);matches=sum(map(len,out))-misses;self.best_matches=max(self.best_matches,matches)
            first=min(((t,b) for b,t in loc),default=None)
            if first is None:prefix=sum(map(len,out))
            else:
                ft,fb=first
                prefix=sum(min(ft,len(r)) for r in out)+sum(ft<len(r) for b,r in enumerate(out) if b<fb)
            self.best_prefix=max(self.best_prefix,prefix)
            if self.rounds<=8 or self.rounds%100==0:
                self.round_history.append(dict(round=self.rounds,seconds=time.monotonic()-start,misses=misses,
                    mean_length=sum(map(len,clauses))/max(1,misses),prefix=prefix,supports=[list(supports[a]) for a in self.unknown]))
            if not clauses:
                key=dict(B=self.B,T=T,q=self.p['q'])
                assert replay(self.p,key)
                self.solutions.append(key)
                if not enumerate_all:status='SAT';break
                block=[-(1+a*self.n+x) if 1+a*self.n+x in positive else 1+a*self.n+x
                       for a in self.unknown for x in range(self.n)]
                self.solver.add_clause(block);self.blocked_solutions+=1
            else:
                tick=time.monotonic();added=0;seen=set()
                for clause,(b,t) in zip(clauses,loc):
                    c=tuple(clause)
                    if c in seen:self.duplicates+=1;continue
                    seen.add(c);self.solver.add_clause(clause);added+=1
                    self.nogoods+=1;self.literal_count+=len(clause)
                    self.lengths[len(clause)]+=1;self.miss_t[t]+=1
                assert added,'Every rejected candidate must violate a new clause'
                self.add_seconds+=time.monotonic()-tick
            if progress and self.rounds%100==0:progress(self.stats('RUNNING',start))
        result=self.stats(status,start);result['released_assumptions']=released;result['remaining_assumptions']=len(preferred)
        if enumerate_all:result['keys']=self.solutions
        elif self.solutions:result['key']=self.solutions[0]
        return result


def solve(p,B,seconds,tag,fixed=None,enumerate_all=False):
    start=time.monotonic();engine=SwapCEGAR(p,B,fixed)
    try:
        result=engine.run(max(.01,seconds-2-(time.monotonic()-start)),enumerate_all,
                          progress=lambda r:write(G/'outputs'/(tag+'.progress.json'),r))
        result['seconds_inclusive']=time.monotonic()-start
        return result
    finally:engine.close()

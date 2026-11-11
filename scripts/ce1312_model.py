"""Exact physical-cell cardinality SAT with replayed 1251 closure cuts.

Each conflicting conjunction of retained window cells yields a clause over
the physical endpoints that can remove it. Fixed background is never removed.
"""
from ce1312_common import *
from pysat.solvers import Minisat22
from pysat.card import ITotalizer

P=ctypes.POINTER(ctypes.c_int)
def arr(xs): return (ctypes.c_int*len(xs))(*xs)
class Instance:
    def __init__(self,ct,ws,base,n=83):
        self.ct=ct;self.ws=ws;self.base=base;self.n=n
        self.lens=list(map(len,ct));self.off=[sum(self.lens[:b]) for b in range(len(ct))]
        self.atoms=[dict(window=w['id'],offset=k,left=(w['i'],w['s']+k),right=(w['j'],w['t']+k)) for w in ws for k in range(w['n'])]
        self.cells=sorted({v[c] for v in self.atoms for c in ('left','right')});self.ci={c:k for k,c in enumerate(self.cells)}
        self.lib=ctypes.CDLL(str(G/'oracle.dylib'));self.fn=self.lib.ec1267_oracle
        self.fn.restype=ctypes.c_char_p;self.fn.argtypes=[P,P,ctypes.c_int,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int]
        self.cta=arr(sum(ct,[]));self.la=arr(self.lens)
        self.ea=arr([self.off[v[c][0]]+v[c][1] for v in self.atoms for c in ('left','right')])
        self.ba=arr([self.off[c[0]]+c[1] for ab in base for c in ab])
        self.fastfn=self.lib.tk1310_close
        self.fastfn.restype=ctypes.c_int
        self.fastfn.argtypes=[P,P,ctypes.c_int,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int,P]
    def removed(self,edits):
        edits=set(map(tuple,edits));return {a for a,v in enumerate(self.atoms) if v['left'] in edits or v['right'] in edits}
    def oracle(self,edits=(),only=None):
        removed=self.removed(edits)
        active=[int(k not in removed and (only is None or k in only)) for k in range(len(self.atoms))]
        return json.loads(self.fn(self.cta,self.la,len(self.ct),self.n,self.ea,len(self.atoms),self.ba,len(self.base),arr(active),0))
    def fastclose(self,edits=()):
        removed=self.removed(edits)
        active=arr([int(k not in removed) for k in range(len(self.atoms))])
        return bool(self.fastfn(self.cta,self.la,len(self.ct),self.n,self.ea,len(self.atoms),self.ba,len(self.base),active))
    def explicit_runs(self,edits):
        removed=self.removed(edits);out=[];a=0
        for w in self.ws:
            start=None
            for k in range(w['n']+1):
                keep=k<w['n'] and a+k not in removed
                if keep and start is None: start=k
                if not keep and start is not None:
                    out.append(dict(id=w['id'],i=w['i'],s=w['s']+start,j=w['j'],t=w['t']+start,n=k-start));start=None
            a+=w['n']
        return out
    def solve(self,cap=120,enumerate_cap=5000,known_upper=None,initial=(),save=None,resume_state=None,progress_path=None,checkpoint_interval=30,verify_each=True):
        beg=time.monotonic(); nc=len(self.cells); clauses={}; optima=[]; iterations=0;lb=0
        optimum=None
        if resume_state:
            optima=[[tuple(c) for c in e] for e in resume_state['optimal_sets']]
            iterations=resume_state['iterations'];lb=resume_state['lower'];optimum=resume_state['minimum']
            initial=list(initial)+resume_state['cut_supports']
        total=ITotalizer(lits=list(range(1,nc+1)),ubound=min(nc,8),top_id=nc)
        solver=Minisat22(bootstrap_with=total.cnf.clauses)
        replays=0;fallback=0;lastsave=beg
        def add(core,active=None):
            nonlocal replays,fallback
            core=tuple(sorted(core)); assert core,'FIXED_BACKGROUND_CONTRADICTION'
            clause=tuple(sorted({self.ci[self.atoms[a][c]]+1 for a in core for c in ('left','right')}))
            if clause in clauses: return
            replays+=1
            if not self.oracle(only=set(core))['cores']:
                assert active is not None,'UNSOUND_INITIAL_SUPPORT'
                core=tuple(sorted(active));fallback+=1
                assert self.oracle(only=set(core))['cores'],'UNSOUND_FULL_SUPPORT'
                clause=tuple(sorted({self.ci[self.atoms[a][c]]+1 for a in core for c in ('left','right')}))
            if clause not in clauses: clauses[clause]=core;solver.add_clause(list(clause))
        for core in initial: add(core)
        for chosen in optima:solver.add_clause([-self.ci[c]-1 for c in chosen])
        status='EXACT' if optimum is not None else 'CAPPED';enum_status='CAPPED' if optimum is not None else 'NOT_STARTED'
        def checkpoint(status,enum_status):
            result=dict(status=status,minimum=optimum,lower=lb,upper=optimum if optimum is not None else known_upper,
                        enumeration=enum_status,optimal_sets=sorted(optima),cells=self.cells,iterations=iterations,cuts=len(clauses),
                        replayed_supports=replays,full_support_fallbacks=fallback,seconds=time.monotonic()-beg,
                        cut_supports=[list(c) for c in clauses.values()])
            if save:
                dest=Path(save);tmp=dest.with_suffix(dest.suffix+'.tmp');write(tmp,result);tmp.replace(dest)
            if progress_path:
                dest=Path(progress_path);tmp=dest.with_suffix(dest.suffix+'.tmp')
                write(tmp,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),minimum=optimum,lower=lb,enumeration=enum_status,
                               finished_optimal_sets=len(optima),iterations=iterations,cuts=len(clauses),seconds_this_session=time.monotonic()-beg,
                               remaining='All cardinality-optimal physical-cell sets not already blocked; exact count unknown.'))
                tmp.replace(dest)
            return result
        while time.monotonic()-beg<cap:
            if lb>=len(total.rhs):
                old=len(total.cnf.clauses); total.increase(ubound=min(nc,max(lb+1,2*total.ubound)))
                for c in total.cnf.clauses[old:]:solver.add_clause(c)
            assumptions=[-total.rhs[lb]] if lb<nc else []
            solver.conf_budget(5000); ok=solver.solve_limited(assumptions=assumptions)
            if ok is None:continue
            if not ok:
                if optimum is not None:enum_status='COMPLETE';status='EXACT';break
                lb+=1
                if known_upper is not None:assert lb<=known_upper,'LOWER_EXCEEDS_WITNESS'
                continue
            model=set(solver.get_model()); chosen=[c for k,c in enumerate(self.cells) if k+1 in model]
            assert len(chosen)<=lb
            out={'cores':[]} if self.fastclose(chosen) else self.oracle(chosen)
            iterations+=1
            if out['cores']:
                active=set(range(len(self.atoms)))-self.removed(chosen)
                for core in out['cores']:add(core,active)
            else:
                assert not verify_each or independent(self.ct,self.ws,self.base,chosen,n=self.n)['survives'],'INDEPENDENT_OPTIMUM_REJECTED'
                optimum=len(chosen);assert optimum==lb
                optima.append(chosen);status='EXACT';enum_status='CAPPED'
                solver.add_clause([-self.ci[c]-1 for c in chosen])
                if len(optima)>=enumerate_cap:break
            if save and time.monotonic()-lastsave>checkpoint_interval:
                checkpoint(status,enum_status);lastsave=time.monotonic()
        solver.delete();total.delete()
        return checkpoint(status,enum_status)

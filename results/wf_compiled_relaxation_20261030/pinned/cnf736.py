"""CNF lazy one-hot encoding, evaluated by chronological inverse transport."""
from common736 import *
from model736 import build,reduce_domains
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver
import sys
def solve(q,cap):
    began=time.monotonic();deadline=began+cap;m=build(q);rr=reduce_domains(m,deadline)
    rounds=0;nogoods=0;calls=0
    def result(s):return {'status':s,'seconds':time.monotonic()-began,'rounds':rounds,'sat_calls':calls,'nogoods':nogoods,'reducer':rr,'encoder':'CNF-MiniSat22','assignment_returned':False}
    if rr['unsat']:
        with Solver(name='m22',bootstrap_with=[[]]) as verifier:assert verifier.solve() is False
        z=result('UNSAT');z['native_empty_clause_verified']=True;return z
    pool=IDPool();bits=[pool.id(('key',a)) for a in range(m['A'])]
    lits=[{k:pool.id(('token',n,k)) for k in sorted(d)} for n,d in enumerate(m['dom'])]
    # MiniSat22 offers bounded conflict calls; no timer thread or helper worker.
    with Solver(name='m22') as sat:
        for a in range(min(3,m['A'])):sat.add_clause([-bits[a]])
        if 'pins' in q:
            for a,b in enumerate(q['pins']['bits']):sat.add_clause([bits[a] if b else -bits[a]])
        for d in lits:
            ls=list(d.values());sat.add_clause(ls)
            if len(ls)>1:
                for clause in CardEnc.atmost(ls,bound=1,vpool=pool,encoding=EncType.seqcounter).clauses:sat.add_clause(clause)
            for k,v in d.items():sat.add_clause([-v,bits[k//2] if k%2 else -bits[k//2]])
        for sib in m['siblings']:
            for i,n in enumerate(sib):
                for other in sib[i+1:]:
                    for k,v in lits[n].items():
                        for bit in (0,1):
                            w=lits[other].get(2*(k//2)+bit)
                            if w:sat.add_clause([-v,-w])
        while time.monotonic()<deadline:
            sat.conf_budget(1000);answer=sat.solve_limited();calls+=1
            if answer is None:continue
            if answer is False:return result('UNSAT')
            positive=set(v for v in sat.get_model() if v>0)
            candidate=[next(k for k,v in d.items() if v in positive) for d in lits];rounds+=1
            bad=[]
            for path,equal in m['pairs']:
                pos=2*(candidate[path[0]]//2)
                for n in path[:-1]:pos=int(m['inverse'][m['lookup'][candidate[n]],pos])
                if (pos==2*(candidate[path[-1]]//2))!=equal:bad.append(path)
            if not bad:return result('SAT')
            for path in bad:sat.add_clause([-lits[n][candidate[n]] for n in path])
            nogoods+=len(bad)
        return result('UNKNOWN')
if __name__=='__main__':
    t=time.monotonic()
    try:z=solve(read(sys.argv[1]),float(sys.argv[3]))
    except TimeoutError as e:z={'status':'UNKNOWN','seconds':time.monotonic()-t,'reason':str(e),'encoder':'CNF-MiniSat22','assignment_returned':False}
    save(sys.argv[2],z)

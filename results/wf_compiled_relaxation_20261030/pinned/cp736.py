"""CP-SAT lazy finite-domain encoding, evaluated by forward composition."""
from common736 import *
from model736 import build,reduce_domains
from ortools.sat.python import cp_model
import sys
def solve(q,cap):
    began=time.monotonic();deadline=began+cap;m=build(q)
    rr=reduce_domains(m,deadline);rounds=0;nogoods=0
    def result(s):return {'status':s,'seconds':time.monotonic()-began,'rounds':rounds,'nogoods':nogoods,'reducer':rr,'encoder':'CP-SAT','assignment_returned':False}
    if rr['unsat']:
        contradiction=cp_model.CpModel();contradiction.add_bool_or([])
        verifier=cp_model.CpSolver();verifier.parameters.num_search_workers=1
        assert verifier.solve(contradiction)==cp_model.INFEASIBLE
        z=result('UNSAT');z['native_empty_clause_verified']=True;return z
    model=cp_model.CpModel();A=m['A'];N=m['N']
    selectors=[model.new_bool_var('selector'+str(a)) for a in range(A)]
    for a in range(min(3,A)):model.add(selectors[a]==0)
    if 'pins' in q:
        for a,b in enumerate(q['pins']['bits']):model.add(selectors[a]==b)
    letters=[];tokens=[]
    for n,allowed in enumerate(m['dom']):
        token=model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(allowed)),'token'+str(n))
        a=model.new_int_var(0,A-1,'letter'+str(n));bit=model.new_bool_var('bit'+str(n))
        model.add_element(a,selectors,bit);model.add(token==2*a+bit)
        tokens.append(token);letters.append(a)
    for sib in m['siblings']:
        if len(sib)>1:model.add_all_different([letters[n] for n in sib])
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=736000001
    while time.monotonic()<deadline:
        solver.parameters.max_time_in_seconds=max(.001,deadline-time.monotonic())
        status=solver.solve(model);rounds+=1
        if status==cp_model.INFEASIBLE:return result('UNSAT')
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return result('UNKNOWN')
        candidate=[solver.value(x) for x in tokens];violations=[]
        # Independently follow the local forward product in reverse time order.
        for path,equal in m['pairs']:
            site=2*(candidate[path[-1]]//2)
            for n in reversed(path[:-1]):site=int(m['U'][m['lookup'][candidate[n]],site])
            if (site==2*(candidate[path[0]]//2))!=equal:violations.append(path)
        if not violations:return result('SAT')
        for path in violations:
            model.add_forbidden_assignments([tokens[n] for n in path],[[candidate[n] for n in path]])
        nogoods+=len(violations)
    return result('UNKNOWN')
if __name__=='__main__':
    t=time.monotonic()
    try:z=solve(read(sys.argv[1]),float(sys.argv[3]))
    except TimeoutError as e:z={'status':'UNKNOWN','seconds':time.monotonic()-t,'reason':str(e),'encoder':'CP-SAT','assignment_returned':False}
    save(sys.argv[2],z)

"""Replay compact necessary-closure minimum/enumeration certificates."""
from ec1267_model import *
import base64
from pysat.card import CardEnc
from ortools.sat.python import cp_model

def run():
    clock('final_replay_before');ws,c=geometry();rows=[]
    for tag in ('S3','U'):
        proof=read(R/f'PROOF_{tag}.json');out=read(R/f'EYE_{tag}.json');ww=ws[:18 if tag=='S3' else 29]
        inst=Instance(eye(),ww,c[tag]['background']);clauses=[]
        for bits in proof['support_bitsets']:
            bits=int.from_bytes(base64.b64decode(bits),'little');core=[a for a in range(len(inst.atoms)) if bits>>a&1]
            assert inst.oracle(only=set(core))['cores']
            clauses.append(sorted({inst.ci[inst.atoms[a][side]]+1 for a in core for side in ('left','right')}))
        enc=CardEnc.atmost(list(range(1,len(inst.cells)+1)),bound=out['minimum']-1,top_id=len(inst.cells),encoding=1)
        with Minisat22(bootstrap_with=clauses+enc.clauses) as sat:assert not sat.solve()
        model=cp_model.CpModel();variables=[model.new_bool_var('e'+str(k)) for k in range(len(inst.cells))]
        for clause in clauses:model.add_bool_or([variables[k-1] for k in clause])
        model.add(sum(variables)<=out['minimum']-1)
        cp=cp_model.CpSolver();cp.parameters.num_search_workers=1;cp.parameters.max_time_in_seconds=60
        cp_status=cp.solve(model);assert cp_status==cp_model.INFEASIBLE,'CROSS_SOLVER_LOWER_REPLAY_FAILED'
        sampled=set(range(min(32,len(out['optimal_sets']))))
        for k,edits in enumerate(out['optimal_sets']):
            assert len(edits)==out['minimum'] and inst.oracle(edits)['close']
            if k in sampled:assert independent(inst.ct,ww,inst.base,edits)['survives']
        if out['enumeration']=='COMPLETE':
            enc=CardEnc.atmost(list(range(1,len(inst.cells)+1)),bound=out['minimum'],top_id=len(inst.cells),encoding=1)
            blocked=[[-inst.ci[tuple(cell)]-1 for cell in e] for e in out['optimal_sets']]
            with Minisat22(bootstrap_with=clauses+enc.clauses+blocked) as sat:assert not sat.solve()
        rows.append(dict(tag=tag,minimum=out['minimum'],lower_UNSAT=True,cross_solver='CP-SAT INFEASIBLE, one worker',native_optima_replayed=len(out['optimal_sets']),independent_optima_resampled=len(sampled),enumeration=out['enumeration']))
        clock('final_replay_selection_complete',**rows[-1])
    dump('REPLAY',dict(rows=rows,all_passed=True));clock('final_replay_complete')
if __name__=='__main__':run()

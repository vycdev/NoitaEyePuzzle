"""Post-seal, descriptive supplied-component diagnostics; no tuning or credit."""
import json
import os
import time
from ortools.sat.python import cp_model
import common476 as c
c.install(); c.history()
from encoder476 import Encoding


def main():
    try:os.nice(5)
    except PermissionError:pass
    pilot=json.loads((c.ROOT/'PILOT.json').read_text())
    assert pilot['status']=='NO_DISCOVERY_GAIN'
    assert (c.ROOT/'PILOT_OUTPUT_SEAL.json').exists()
    c.clock('postseal_stall_before')
    rows=[]
    # Fixed5s per group, one exposed packet, fixed namespace; no iterative
    # adjustment or continuation after a capped probe.
    tag=425200002
    packet=json.loads((c.ROOT/f'generated/solver/packet{tag}.input.json').read_text())
    answer=json.loads((c.ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text())
    key=answer['key'];order=[]
    for row in answer['plaintext']:
        for x in row:
            if x not in order:order.append(x)
    order+=sorted(set(range(key['a']))-set(order))
    R=[key['read'][j] for j in order]
    U=[key['actions'][j] for j in order]
    flat=c.canon(x for row in answer['plaintext'] for x in row)
    for i,group in enumerate(('base_S_R','effective_actions_U','plaintext_P','full_key')):
        c.clock(group+'_probe_before');before=time.monotonic();E=Encoding(packet)
        if group in ('base_S_R','full_key'):
            for v,x in zip(E.S,key['S']):E.model.add(v==x)
            for v,x in zip(E.R,R):E.model.add(v==x)
        if group in ('effective_actions_U','full_key'):
            for vs,xs in zip(E.U,U):
                for v,x in zip(vs,xs):E.model.add(v==x)
        if group=='plaintext_P':
            for v,x in zip(E.flat,flat):E.model.add(v==x)
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        solver.parameters.max_time_in_seconds=5;solver.parameters.random_seed=476000300+i
        status=solver.solve(E.model)
        assert status != cp_model.INFEASIBLE, 'supplied planted component rejected'
        witness_file=None
        if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            from solver270 import physical,legal
            from source_probability import probability
            textflat=tuple(solver.value(v) for v in E.flat)
            foundkey=E.witness(solver)
            text=c.history().split(textflat,packet['params']['lengths'])
            assert textflat==c.canon(textflat)
            assert legal(foundkey) and physical(foundkey,text)==packet['ciphertext']
            assert c.history().old.encode(foundkey,text)==packet['ciphertext']
            assert c.history().old.decode(foundkey,packet['ciphertext'])==text
            source=probability(packet['params'],text)
            assert source>0
            witness_file=f'generated/solver/stall_{group}.witness.json'
            c.save(witness_file,dict(key=foundkey,plaintext=textflat,source=str(source),exact_reencryption=True))
        rows.append(dict(group=group,cap=5,status=solver.status_name(status),solver_seconds=solver.wall_time,
            seconds=time.monotonic()-before,conflicts=solver.num_conflicts,branches=solver.num_branches,
            binary_propagations=solver.response_proto.num_binary_propagations,
            integer_propagations=solver.response_proto.num_integer_propagations,
            witness_sha256=c.digest(c.ROOT/witness_file) if witness_file else None,
            independent_replay_and_Fraction_scoring=witness_file is not None))
    c.save('STALL.json',dict(tag=tag,scope='Post-pilot exposed supplied-component diagnostics, not ciphertext-only recovery, not fresh, not a causal complexity proof; frozen pilot and binding stop unchanged',
        rows=rows,checkpoint=c.clock('postseal_stall_checkpoint')))

if __name__=='__main__':main()

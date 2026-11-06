"""Post-pilot, synthetic-only circuit size/search growth diagnostics."""
from nf1136_pilot import *

def diagnostic(ct,label,cap=60):
    """Same frozen constraints; stop at the first witness in each setting.

    This explicit post-pilot diagnostic does not enumerate a complete key set
    and cannot pass recovery or turn a positive prefix into an OPEN census.
    """
    start=time.monotonic();settings=[];keys=[];ip=G/f'inputs/{label}.json';write(ip,dict(ciphertext=ct))
    for k in range(4):
        before=time.monotonic();model,origins,nodes,paths,info=build('STABLE_EXTRACT',k,ct)
        remaining=start+cap*(k+1)/4-time.monotonic()
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,remaining)
        solver.parameters.random_seed=1136;solver.parameters.stop_after_first_solution=True
        solver.parameters.enumerate_all_solutions=True;solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
        cb=Collector('STABLE_EXTRACT',k,ct,83,27,origins,nodes,paths)
        log=G/f'outputs/{label}_k{k}.log'
        with log.open('w')as f:
            solver.log_callback=lambda s:f.write(s+'\n');status=solver.solve(model,cb)
        keys.extend(cb.keys);assert len(cb.keys)<=1
        settings.append(dict(mechanical=k,status='WITNESS'if cb.keys else'UNSAT'if status==cp_model.INFEASIBLE else'CAPPED',solver_status=solver.status_name(status),seconds=time.monotonic()-before,conflicts=solver.num_conflicts,branches=solver.num_branches,solver_wall_seconds=solver.wall_time,log=pin(log),**info))
    obj=dict(model='STABLE_EXTRACT',n=83,A=27,status='WITNESS'if keys else'CAPPED',keys=keys,key_families=len(keys),key_count=sum(w['multiplicity']for w in keys),key_count_kind='lower_bound',complete_key_set=False,first_witness_diagnostic=True,settings=settings,seconds=time.monotonic()-start,cap=cap)
    op=G/f'outputs/{label}.json';write(op,obj)
    return obj,dict(label=label,input=pin(ip),output=pin(op),cap=cap,seconds=time.monotonic()-start)

def main():
    clock('stage2_ladder_before');assert not read(R/'PILOT1136.json')['POWERED']
    ct=read(G/'inputs/pilot_0.json')['ciphertext']
    # Fixed crossed ladder: bodies and clocks both vary. No truth hint,
    # regrading or consumer modification follows these diagnostic outcomes.
    configurations=[(1,8),(3,8),(9,8),(9,12),(9,16),(9,24),(9,49)]
    write(R/'LADDER_PLAN1136.json',dict(before_ladder=True,parent=pin(G/'inputs/pilot_0.json'),configurations=configurations,cap_seconds=60,settings=list(range(4)),consumer_constraints='Unchanged frozen build() and literal Collector; explicit diagnostic parameter stop_after_first_solution=True. At most one witness per setting, no complete positive key-set claim.',purpose='Measure first-witness search/model growth and conflicts, avoiding enormous short-prefix permutation dumps; no pilot regrading. A prefix key count is not a bound on full-packet survivors. No forecast from candidate rate alone.'))
    rows=[]
    for i,(b,nclock)in enumerate(configurations):
        clock('ladder_packet_before',bodies=b,clocks=nclock)
        clipped=[r[:nclock]for r in ct[:b]];label=f'ladder_{b}_{nclock}'
        obj,rec=diagnostic(clipped,label,60)
        rows.append(dict(bodies=b,clocks=nclock,observations=sum(map(len,clipped)),status=obj['status'],key_count=obj['key_count'],key_families=obj['key_families'],seconds=obj['seconds'],settings=obj['settings'],call=rec))
        write(R/'LADDER1136.json',dict(status='RUNNING',rows=rows))
    # A total-assignment upper bound is stated honestly. It is not multiplied
    # by a measured prefix rate to pretend to forecast a constrained tree.
    pilot=read(R/'PILOT1136.json');first=pilot['plants'][0]['settings']
    full_nodes=max((s.get('trie_nodes',0)for s in first),default=0)
    queue=read(ROOT/'results/lettertick_1105_20261106/JOBQUEUE1105.json')
    write(G/'ladder_diagnostics.json',dict(status='COMPLETE_DIAGNOSTICS',rows=rows))
    write(R/'FORECAST1136.json',dict(status='NO_SUPPORTED_40H_COMPLETION_ESTIMATE',full_packet_trie_nodes=full_nodes,unconstrained_plaintext_tree_log10=full_nodes*math.log10(27),four_settings_plaintext_paths_log10=math.log10(4)+full_nodes*math.log10(27),four_settings_naming_tuples_log10=math.log10(4)+math.lgamma(84)/math.log(10),tree_bound='At most4*27^trie_nodes plaintext paths, and at most4*83! full named keys. The latter is tighter for this full packet. These loose bounds do not establish practical completion or a remaining search-tree size.',measured_diagnostics=pin(G/'ladder_diagnostics.json'),request_draft_ready=False,request_reason='Capped full packets and truncated diagnostics do not bound remaining exact enumeration or UNSAT search. No evidenced <=40h estimate.',rank_against_JOBQUEUE1105=dict(queue_pin=pin(ROOT/'results/lettertick_1105_20261106/JOBQUEUE1105.json'),new1796='Not eligible for a queue request without a supported completion estimate; remains below previously eligible jobs. No queue submission or long-job access.'),queue_top_level_keys=list(queue)if isinstance(queue,dict)else None))
    write(R/'LADDER1136.json',dict(status='COMPLETE_DIAGNOSTICS',rows=rows,forecast=pin(R/'FORECAST1136.json')))
    clock('stage2_ladder_complete');checkpoint('stage2 unpowered circuit ladder and bounded forecast assessment')
if __name__=='__main__':main()

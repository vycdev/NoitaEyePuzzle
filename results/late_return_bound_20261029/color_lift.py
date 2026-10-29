"""Exact source-aware coloring lift of the optimal same-clock partitions.

Adds every within-body return-word consistency cut. This is still a
relaxation: a consistent per-word endpoint function need not be generated
by one set of letter permutations.
"""
from common import *
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from ortools.sat.python import cp_model
from validate import recount
from relaxation import PREFIX,slope
from card_word_cuts import separate

def main():
    clock('Stage2 source-aware color lift before')
    q=json.loads((GEN/'inputs.jsonl').read_text().splitlines()[0])
    pt=q['pt'];raw=json.loads((GEN/'partition_bound.json').read_text())
    words=raw['words'];model=cp_model.CpModel();N=83
    color={};variables=[];X=[]
    for i,word in enumerate(words):
        row=[]
        for t,c in enumerate(word):
            key=t,c
            if key not in color:
                v=model.new_int_var(0,N-1,f'color{len(color)}');color[key]=v;variables.append(v)
            row.append(color[key])
        X.append(row)
    # Preserve each exact same-clock partition and universally avoid doubles.
    for t in range(max(LENGTHS)):
        model.add_all_different([color[t,c] for c in sorted(set(s[t] for s in words if t<len(s)))])
    for row in X:
        for a,b in zip(row,row[1:]):model.add(a!=b)
    # Global physical-label naming is free. Break only that genuine symmetry.
    model.add(X[0][0]==0)
    groups=defaultdict(list)
    for i,word in enumerate(pt):
        for s,t in combinations(range(len(word)),2):
            groups[tuple(word[s:t])].append((i,s,t,word[t]))
    cutgroups=0;occurrences=0
    for w,occ in groups.items():
        ends=sorted(set(x[3] for x in occ))
        if len(ends)<2:continue
        cutgroups+=1
        endpoint=model.new_int_var_from_domain(cp_model.Domain.from_values(ends),f'endpoint{cutgroups}')
        for i,s,t,e in occ:
            yes=model.new_bool_var(f'return{occurrences}');occurrences+=1
            model.add(X[i][s]==X[i][t]).only_enforce_if(yes)
            model.add(X[i][s]!=X[i][t]).only_enforce_if(yes.Not())
            model.add(endpoint==e).only_enforce_if(yes)
    # Exact concentration counts (including all diagonal terms).
    H=[];squares=[];ns=[]
    for i,row in enumerate(X):
        row=row[OPEN[i]:];ns.append(len(row));hist=[]
        for label in range(N):
            matches=[]
            for t,v in enumerate(row):
                yes=model.new_bool_var(f'H{i}_{label}_{t}')
                model.add(v==label).only_enforce_if(yes)
                model.add(v!=label).only_enforce_if(yes.Not())
                matches.append(yes)
            count=model.new_int_var(0,len(row),f'count{i}_{label}')
            model.add(count==sum(matches));hist.append(count)
            sq=model.new_int_var(0,len(row)**2,f'sq{i}_{label}')
            model.add_multiplication_equality(sq,[count,count]);squares.append(sq)
        H.append(hist)
    M=sum(ns);pooled_sq=[]
    for label in range(N):
        total=model.new_int_var(0,M,f'total{label}');model.add(total==sum(H[i][label] for i in range(9)))
        sq=model.new_int_var(0,M*M,f'total_sq{label}');model.add_multiplication_equality(sq,[total,total]);pooled_sq.append(sq)
    b_floor=F('110.904');c_floor=F('32.509')
    model.add((N*sum(pooled_sq)-M*M)*b_floor.denominator>=M*b_floor.numerator)
    # C6 numerator = N*(pooled_sq-sum within_sq)-M^2+sum n_i^2.
    model.add((N*(sum(pooled_sq)-sum(squares))-M*M+sum(n*n for n in ns))*c_floor.denominator>=M*c_floor.numerator)
    model.add_decision_strategy(variables,cp_model.CHOOSE_FIRST,cp_model.SELECT_MIN_VALUE)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=300
    solver.parameters.random_seed=256000003
    solver.parameters.log_search_progress=True
    dump('COLOR_LIFT_MODEL.json',dict(color_variables=len(color),cut_groups=cutgroups,
        return_occurrences=occurrences,variables=len(model.Proto().variables),constraints=len(model.Proto().constraints),
        seconds=300,source_packet=q['trial'],fixed_late_count=raw['optimal_late_count_at_F1'],
        source_scope='one supplied S0 path; no full S0-law optimization',
        cuts='all within-body plaintext-word endpoint consistency cuts',
        code=pin(OUT/'color_lift.py')))
    (GEN/'color_lift_model.pbtxt').write_text(str(model.Proto()))
    clock('Stage2 color lift before solve');start=time.monotonic();status=solver.solve(model)
    result=dict(status=solver.status_name(status),elapsed_seconds=time.monotonic()-start,
        statistics=solver.response_stats(),cut_groups=cutgroups,return_occurrences=occurrences,
        limitation='word consistency does not suffice for a fixed letter-action realization; source is one supplied path')
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        S=[[solver.value(v) for v in row] for row in X]
        v=recount(S);assert v['S2']==v['bins'][3]==raw['optimal_late_count_at_F1']
        assert v['bins'][:3]==[0,0,0] and not v['doubles']
        assert F(*v['b_fraction'])>=b_floor and F(*v['C6_fraction'])>=c_floor
        assert not separate(pt,S)
        result.update(scalars=v,F_late=1,slope=slope(v['bins'][:4]),
            independent_cut_violations=0,all_scalar_floors=True)
        dump('generated/color_lift_words.json',S)
    dump('COLOR_LIFT.json',result);clock('Stage2 color lift checkpoint '+solver.status_name(status))

if __name__=='__main__':main()

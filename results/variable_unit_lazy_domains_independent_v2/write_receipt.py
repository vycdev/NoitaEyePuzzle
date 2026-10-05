import json
p='results/variable_unit_lazy_domains_independent_v2/completion.json'
obj={
 'status':'PASS',
 'audit':'Independent synthetic/source audit of on-demand variable-unit domain solver',
 'candidate_solver_sha256':'f6e712b83c0971d190429dabf4e990e1ab06005066aee25e15cd48b062e4b153',
 'baseline_solver_sha256':'3988914ce353f77bfc3e775288d11f8b9bebde8606a8833716a7ceb478166f89',
 'started_sha256':'dea5c13dbb6aa199f444293fbd6fcee09be2477738e399d211e6e0139382e45c',
 'results_path':'results/variable_unit_lazy_domains_independent_v2/audit_results.json',
 'results_sha256':'d14ad3a3e2eda6887c11e1245e701c0c963a1345d8beeb3d69f5ca65cd35419b',
 'tested':'11,169 chain reachability comparisons; 4,091 lazy-domain predicate comparisons against direct token-placement enumeration; 126 fixed-seed tiny solver cases against independent exhaustive assignment/placement oracle, including six targeted fixtures and 120 random cases. Candidate and baseline matched oracle statuses in all uncapped cases; 34 matches had literal verification and 92 finite-source exclusions; zero caps.',
 'environment':'Python optimize flag 0; fixed seed 20261005.',
 'limits':'Synthetic only. No Eye data, corpus, or private fixtures were opened. The test sizes do not establish full-source performance or completeness beyond the exercised bounded cases.',
 'source_review_note':'The lazy predicate tests each label occurrence chain independently and memoizes (label,unit); this matches eager domain membership because other labels are intentionally unconstrained in that per-label necessary domain. One untested engineering caveat: chain_possible uses recursive DFS and only switches to full DP at 2,048 visits; a sufficiently deep successful chain may hit Python recursion depth before the fallback. This is a possible crash/performance limitation, not evidence of a false negative in the bounded tests.'
}
with open(p,'w',encoding='utf-8',newline='\n') as f: json.dump(obj,f,ensure_ascii=False,indent=2); f.write('\n')

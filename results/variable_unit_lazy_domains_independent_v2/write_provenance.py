import hashlib, json
root='results/variable_unit_lazy_domains_independent_v2/'
path=root+'run_audit.py'
h=hashlib.sha256(open(path,'rb').read()).hexdigest()
obj={
 'status':'PROVENANCE_CAVEAT',
 'audit_driver_path':path,
 'audit_driver_sha256_observed_after_execution':h,
 'pre_run_driver_hash_recorded':False,
 'started_record_scope':'STARTED.json recorded the candidate and baseline solver hashes, high-level test menu, and seed, but did not bind the audit driver bytes or specify every generated-loop count.',
 'actual_fixed_execution_details':{
  'chain_comparisons':11169,
  'chain_menu':'body length 1..5; occurrence index combinations of size min(body_length,3); source length 0..7; position combinations of size min(source_length,3); width 1..3; max width 1..3.',
  'domain_predicate_comparisons':4091,
  'solver_cases':126,
  'solver_menu':'6 named fixed fixtures plus 120 generated cases from seed 20261005; each generated case has 1..3 bodies, body lengths 1..5, labels 0..2, source lengths 1..8, max unit width 1..3; node cap 100000.',
  'oracle':'independent assignment enumeration over all substrings of the sources up to the max width, followed by literal body substring placement checks.'
 },
 'impact':'The exact driver source and actual loop counts are now preserved for reproducibility, but the STARTED record cannot support a claim that those exact driver bytes/counts were preregistered before execution. The existing synthetic comparisons remain evidence for the recorded bounded run; no rerun or STARTED rewrite was performed.'
}
with open(root+'provenance.json','w',encoding='utf-8',newline='\n') as f: json.dump(obj,f,indent=2); f.write('\n')
print(json.dumps(obj,indent=2))

"""Training-only solver timing diagnosis, before generating the fresh pilot."""
from pc1118_builder import *
from concurrent.futures import ProcessPoolExecutor
import pc1118_model as baseline

def configured_solve(mode):
 source=Path(baseline.__file__).read_text();tree=ast.parse(source);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='solve');segment=ast.get_source_segment(source,node)
 extra={'off':'solver.parameters.cp_model_presolve=False;','one':'solver.parameters.max_presolve_iterations=1;'}[mode]
 segment=segment.replace('solver.parameters.symmetry_level=0;',extra+'solver.parameters.symmetry_level=0;');ns=dict(baseline.__dict__);exec(compile(segment,'pc1118_training_timing','exec'),ns);return ns['solve']

def call(job):
 c=read(R/'BUILDER1118_calibration.json')['cases'][job['case']];x=read(ROOT/c['answer']['path']);ct=read(ROOT/c['input'if job['kind']=='plant'else'null']['path'])['ciphertext'];hits=independent_detect(ct);rule=read(R/'CORERULE1118.json')['rule'];out=configured_solve(job['mode'])(x['member'],ct,hits,rule,cap=20,limit=256);p=G/f"outputs/timing_{job['mode']}_{job['kind']}{job['case']}.json";write(p,out)
 return dict(**job,member=x['member']['name'],**{k:v for k,v in out.items()if k!='witnesses'},output=pin(p),true_key_found=any(all(w['naming'].index(y)==x['naming'].index(y)for y in set(sum(ct,[])))for w in out['witnesses'])if job['kind']=='plant'else False)

def main():
 clock('stage2_timing_probe_before');assert (R/'CALIBRATION1118.json').exists();jobs=[dict(mode=mode,kind=kind,case=i)for mode in ['off','one']for i in range(4)for kind in ['plant','null']]
 with ProcessPoolExecutor(max_workers=2)as pool:rows=list(pool.map(call,jobs))
 stats=[]
 for mode in ['off','one']:
  rr=[r for r in rows if r['mode']==mode];stats.append(dict(mode=mode,true_keys_found=sum(r['true_key_found']for r in rr),keys=sum(r['key_count']for r in rr),complete=sum(r['count_exact']for r in rr),total_branches=sum(r['branches']for r in rr),median_build_seconds=sorted(r['build_seconds']for r in rr)[len(rr)//2]))
 chosen=max(stats,key=lambda x:(x['true_keys_found'],x['keys'],x['complete'],x['total_branches'],x['mode']=='one'))['mode'];write(R/'TIMING1118.json',dict(status='TRAINING_ONLY',rows=rows,stats=stats,chosen=chosen,selection='True keys found, then witnesses, complete calls, branch progress; final tie one-presolve-iteration. Calibration only; no pilot or gate cases generated yet.',baseline_model=pin(ROOT/'scripts/pc1118_model.py'),source=pin(ROOT/'scripts/pc1118_timing.py')))
 # Configuration changes only CP-SAT scheduling, never equations or the rule.
 # Retest the complete reduced projection and supplied/fault rungs before use.
 import pc1118_controls as controls
 controls.solve=configured_solve(chosen);new=controls.small_and_full();old=read(R/'CONTROLS1118.json');assert [(x['exact_key_count'],x['exact_plaintext_classes'])for x in new['reduced']]==[(x['exact_key_count'],x['exact_plaintext_classes'])for x in old['reduced']]
 new.update(presolve_mode=chosen,timing=pin(R/'TIMING1118.json'),configuration_source=pin(ROOT/'scripts/pc1118_timing.py'),all_cores_imposed_mutant=old['all_cores_imposed_mutant'],historical_mutant_reuse='Same unmodified solve_all function and model source SHA; configuration wrapper changes only optional solve parameters, so168historical replay counts are preserved without repeating them.')
 write(R/'CONTROLS_PILOT1118.json',new);clock('stage2_timing_probe_complete',chosen=chosen);checkpoint('stage2 training-only presolve diagnosis and configured controls')
if __name__=='__main__':main()

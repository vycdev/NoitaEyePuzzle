"""Post-answer synthetic ambiguity anatomy; no tuning or Eye inputs."""
from fn1074_solver import *
def main():
 clock('anatomy_before');ins=read(R/'FREE_PILOT_INPUT1074.json')['entries'];outs=read(R/'FREE_PILOT_OUTPUT1074.json')['outputs'];rows=[]
 for e in ins:
  c=next(o['call']for o in outs if(o['model'],o['case'],o['kind'])==(e['model'],e['case'],'input'));o=read(ROOT/c['output']['path']);ss=o['solutions'];ct=read(ROOT/e['input']['path'])['ciphertext'];answer=read(ROOT/e['answer']['path']);names={tuple(s['inverse'])for s in ss};classes={};sample=ss if o['status']=='COMPLETE'else ss[::max(1,len(ss)//64)]
  # Sample each observed naming and both q boundary outcomes, with a bounded
  # independent check. This is a lower bound unless every output is checked.
  if o['status']!='COMPLETE':
   indices={0,len(ss)-1}
   indices.update(range(0,len(ss),max(1,len(ss)//64)));sample=[ss[i]for i in sorted(indices)]
  for s in sample:
   pt=decode_solution(e['model'],ct,s);assert pt is not None;h=digest(pt);classes[h]=sum(a==b for x,y in zip(pt,answer['plaintext'])for a,b in zip(x,y))
  rows.append(dict(model=e['model'],case=e['case'],solver_status=o['status'],legal_key_count=len(ss),distinct_observed_namings=len(names),decoded_witnesses=len(sample),independently_verified_distinct_namings=len({tuple(s['inverse'])for s in sample}),certified_distinct_plaintexts=len(classes),all_classes_exhausted=o['status']=='COMPLETE',correct_range=[min(classes.values()),max(classes.values())],selected_correct=read(R/f'PILOT1074_free_{e["model"]}.json')['grades'][e['case']]['correct'],q_multiplicity_warning='Many q values share a plaintext; distinct rank namings and plaintext hashes are counted separately. Bounds refer only to saved solutions when capped.'))
 f=read(R/'FORECAST1074.json');write(R/'ANATOMY1074.json',dict(status='PASS',rows=rows,marginal_forecast=[dict(model=p['model'],bits=p['mean_marginal_bits'],allowed=p['mean_allowed_fraction'],log2_row_marginal_naming_heuristic=p['naming_bits']-p['unary_information_bits'],log2_rank_domain_product_upper_bound=p['independent_rank_product_log2'])for p in f['plants']],naive_expected_log2=f['independent_model_expected_survivors_log2'],interpretation='The independent-letter expectation below one is contradicted by explicit legal witnesses; it is not a calibrated expectation. Repeated constraints share83rank variables, prose source ranks are highly nonuniform, and global all-different/binary relations matter. Four engineering packets provide a prospective marginal forecast, not a population estimate. No result changes the frozen gates.'))
 clock('anatomy_complete');checkpoint('certified free-naming ambiguity anatomy without gate regrading')
if __name__=='__main__':main()

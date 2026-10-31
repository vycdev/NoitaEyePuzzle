print('774_GRADE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import *
clock('grading_before')
model=load('evaluator_model774',OLD/'generated/code/model518.py')
def truth(tag):
 p=packet(tag)['params'];pk,ans=model.plant(p,tag);assert pk['ciphertext']==packet(tag)['ciphertext'];return ans

def grade(hit,ans,p):
 seq=hit.get('raw_plaintext',hit['plaintext']);text=split(seq,p['lengths']);key=hit['key'];ct=physical_positions(key,text);assert ct==packet(current_tag)['ciphertext'] and physical_gather(key,text)==ct and legal(key,p)
 assert tree(text)==p['prefix'] and probability(p,text)>0
 true=flatten(ans['plaintext']);A=p['a'];correct=max(sum(x==perm[y] for x,y in zip(true,seq)) for perm in itertools.permutations(range(A)))
 keep=[];at=0
 for n in p['lengths']:keep.extend(range(at+1,at+n));at+=n
 cr=max(sum(true[i]==perm[seq[i]] for i in keep) for perm in itertools.permutations(range(A)))
 return dict(plant_equivalent=canon(seq)==canon(true),G=correct/len(seq),G_r=cr/len(keep),correct=correct,correct_r=cr,changed=len(seq)-correct,class_id=objsha(canon(seq)),physical_replays=2,positive_source=True)
rows=read('LADDER_UNGRADED.json');census=read('CENSUS_UNGRADED.json');graded=[];cgraded=[];cache={};physical_count=0
for r in rows:
 if r['status']=='NOT_RUN' or not r.get('output'):graded.append(r);continue
 current_tag=r['tag'];pk=packet(current_tag);out=read(r['output']);assert sha(D/r['output'])==r['output_sha'];cache.setdefault(current_tag,truth(current_tag));ans=cache[current_tag]
 grades=[grade(hit,ans,pk['params']) for hit in out['classes']];physical_count+=len(grades)
 graded.append({**r,'grade':grades[0] if grades else None,'conflict_counter_kind':'UNMEASURED' if r.get('conflicts') is None else 'LOWER_BOUND' if r['status']=='CAP' else 'OBSERVED','cpu_kind':'CENSORED' if r.get('first_class_cpu') is None else 'OBSERVED_EVENT'})
for r in census:
 if r['status']=='NOT_RUN' or not r.get('output'):cgraded.append(r);continue
 current_tag=r['tag'];pk=packet(current_tag);out=read(r['output']);assert sha(D/r['output'])==r['output_sha'];cache.setdefault(current_tag,truth(current_tag));ans=cache[current_tag];plant_id=objsha(canon(flatten(ans['plaintext'])));ids=set();plants=0;rivals=0
 for hit in out['classes']:
  g=grade(hit,ans,pk['params']);physical_count+=1;ids.add(g['class_id']);plants+=g['plant_equivalent'];rivals+=not g['plant_equivalent']
 assert len(ids)==out['unique_classes'];assert len(out['class_ids'])==len(ids)
 assert legal(ans['key'],pk['params']) and physical_positions(ans['key'],ans['plaintext'])==pk['ciphertext'] and physical_gather(ans['key'],ans['plaintext'])==pk['ciphertext'] and probability(pk['params'],ans['plaintext'])>0
 other_ids={row['grade']['class_id'] for row in graded if row['tag']==current_tag and row.get('grade')};combined_ids=ids|other_ids|{plant_id}
 b=out['binding_census'];all_positive=sum(v['source_classes'] for v in b);first_positive=sum(v['first_positive'] for v in b);any_positive=sum(v['source_classes']>0 for v in b);max_all=max(v['source_classes'] for v in b)
 cgraded.append({**r,'plant_among_classes':plant_id in ids,'plant_classes':plants,'rival_classes':rivals,'combined_certified_class_lower_bound':max(len(combined_ids),max_all),'known_plant_not_added_to_census':True,'all_binding_64':dict(draws=len(b),all_source_class_occurrences=all_positive,first_source_positive=first_positive,any_binding_positive=any_positive,max_classes_single_key=max_all,capped=sum(v['capped'] for v in b),full_bindings_observed=sum(v['all_bindings_observed'] for v in b),qualification='complete only for uncapped keys; capped counts are lower bounds'),'conditional_acceptance':out['evaluations']/out['raw_draws'],'accepted_draws_per_CPU':out['evaluations']/out['search_cpu'],'raw_draws_per_CPU':out['raw_draws']/out['search_cpu'],'zero_hit_upper95_per_draw':1-.05**(1/out['evaluations']) if out['source_positive']==0 else None,'class_count_bound':'census-specific lower bound '+str(len(ids)),'population_rate':out['source_positive']/out['evaluations'] if out['source_positive'] else None})
save('GRADE_ROWS.json',graded);save('CENSUS_ROWS.json',cgraded)
state=ledger_load(D/'CONTROL_LEDGER.json');repairs=read('REPAIRS.json');state['repairs']={kind:sum(r.get('counted',False) and r['kind']==kind for r in repairs) for kind in ['logic','no_value','formatting']}
unexpected=[dict(tag=r['tag'],method=r['method'],exit=r.get('exit'),stem=r.get('stem')) for r in rows+census if r.get('exit') not in [None,0,3,124,155]]
save('UNEXPECTED_EXITS.json',unexpected)
if unexpected:state['controls_pass']=False
seal_state(state)
res=finalize(D/'CONTROL_LEDGER.json',graded,cgraded);validate(res);save('FINAL_LABEL.json',res);(D/'TABLES.md').write_text(render(res));save('GRADE_STATUS.json',dict(physical_classes_checked=physical_count,outputs_sealed_before_truth=True,truth_process_separate=True,checkpoint=clock('grading_checkpoint')))

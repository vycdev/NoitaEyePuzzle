print('785_EVALUATOR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sampler785 import *
from consumers785 import *
clock('evaluation_before')
def grade(hit,ans,pk):
 p=pk['params'];seq=hit['raw_plaintext'];tt=split(seq,p['lengths']);key=hit['key'];assert legal(key,p) and encode(key,tt)==pk['ciphertext'] and positions(key,tt)==pk['ciphertext'] and positions(key,pk['ciphertext'],True)==tt;assert tree(tt)==p['prefix'] and probability(p,tt)>0
 true=flatten(ans['plaintext']);a=p['a'];correct=max(sum(x==perm[y] for x,y in zip(true,seq)) for perm in itertools.permutations(range(a)));keep=[];at=0
 for n in p['lengths']:keep+=list(range(at+1,at+n));at+=n
 cr=max(sum(true[i]==perm[seq[i]] for i in keep) for perm in itertools.permutations(range(a)))
 return dict(plant_equivalent=canon(seq)==canon(true),G=correct/len(seq),G_r=cr/len(keep),correct=correct,correct_r=cr,class_id=objsha(canon(seq)),physical_replays=2,positive_source=True)
rows=read('MAIN_ROWS.json')+(read('REPORT_ROWS.json') if (D/'REPORT_ROWS.json').exists() else []);out=[];checks=0
for r in ordered(rows):
 pk=packet(r['tag']);assert shape(pk)['labels']==r['labels'] and shape(pk)['shape']==r['shape'];ans=read(f"generated/evaluator/{r['tag']}.json");hit=None
 if r.get('output'):
  path=D/r['output'];assert sha(path)==r['output_sha'];value=read(r['output']);hits=value['classes'];assert bool(hits)==(r['first_class_cpu'] is not None)
  if hits:hit=grade(hits[0],ans,pk);checks+=1
 out.append({**r,'grade':hit,'counter_kind':'censored lower-bound progress snapshot' if r['status']=='CAP' else 'observed completed worker counters','no_class_kind':'CPU-censored random search, not exhaustive absence' if r['status']=='NO_CLASS' else None})
save('GRADE_ROWS.json',out)
crows=[]
for r in read('CENSUS_UNGRADED.json'):
 if not r.get('output'):crows.append(r);continue
 path=D/r['output'];assert sha(path)==r['output_sha'];value=read(r['output']);pk=packet(r['tag']);ans=read(f"generated/evaluator/{r['tag']}.json");ids=set();plants=rivals=0
 for h in value['classes']:
  g=grade(h,ans,pk);ids.add(g['class_id']);plants+=g['plant_equivalent'];rivals+=not g['plant_equivalent'];checks+=1
 assert len(ids)==value['unique_classes'];b=value['binding_census'];draws=value['evaluations'];pos=value['source_positive'];crows.append({**r,'unique_classes':len(ids),'plant_classes':plants,'rival_classes':rivals,'all_binding':dict(draws=len(b),bindings=sum(x['all_bindings_observed'] for x in b),source_classes=sum(x['source_classes'] for x in b),capped=sum(x['capped'] for x in b)),'rate':pos/draws if pos else None,'zero_hit_upper95_per_draw':1-.05**(1/draws) if not pos else None,'unique_class_kind':'sample-specific lower bound','full_depth':value['full_depth'],'source_positive':pos,'draws':draws})
save('CENSUS_ROWS.json',crows)
summary=[]
for cell in PRIMARY:
 rr=[r for r in crows if r['cell']==cell];summary.append(dict(cell=cell,packets=len(rr),draws=sum(r.get('draws',0) for r in rr),full_depth=sum(r.get('full_depth',0) or 0 for r in rr),source_positive=sum(r.get('source_positive',0) or 0 for r in rr),unique_per_packet=[r.get('unique_classes') for r in rr],median_unique=statistics.median(r['unique_classes'] for r in rr if r.get('unique_classes') is not None),all_binding_draws=sum(r.get('all_binding',{}).get('draws',0) for r in rr),all_binding_classes=sum(r.get('all_binding',{}).get('source_classes',0) for r in rr)))
save('CENSUS_SUMMARY.json',summary)
st=ledger(D/'CONTROL_LEDGER.json');repairs=read('REPAIRS.json');st['repairs']={kind:sum(r.get('counted',False) and r['kind']==kind for r in repairs) for kind in ['logic','no_value','formatting']};unexpected=[r for r in out if r['status'] in ['ERROR','INTERRUPTED']]
if unexpected:st['controls_pass']=False
seal(st);res=finalize(D/'CONTROL_LEDGER.json',out,summary);validate(res,D/'CONTROL_LEDGER.json',out);save('FINAL_LABEL.json',res);(D/'TABLES.md').write_text(render(res))
if not st['controls_pass']:
 save('COUNT_PATTERN.json',dict(union=res['union'],R4_high=res['union']['R4']>=6,I4_high=res['union']['I4']>=6,I4_middle=2<=res['union']['I4']<=5,qualification='Descriptive counts only. Official first-match labels remain FAILED_CONTROL because operational worker/shutdown controls failed; control state is not overridden.'))
projected=read('PROJECTIONS.json')['counts'];unions={cell:len({r['tag'] for r in out if r['cell']==cell and r.get('first_class_cpu') is not None}) for cell in CELLS}
save('PROJECTION_SCORE.json',[dict(cell=cell,method=m,projected=projected[cell][m],observed=res['summary'][cell][m]['hits'],absolute_error=abs(projected[cell][m]-res['summary'][cell][m]['hits'])) for cell in CELLS for m in METHODS]+[dict(cell=cell,method='union',projected=projected[cell]['union'],observed=unions[cell],absolute_error=abs(projected[cell]['union']-unions[cell])) for cell in CELLS])
save('EVALUATION.json',dict(physical_classes=checks,all_search_outputs_sealed_before_truth=True,separate_evaluator_process=True,unexpected_exits=len(unexpected),checkpoint=clock('evaluation_checkpoint')))

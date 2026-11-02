"""Cohort generator and post-seal evaluator; no answer opens in solver process."""
from nulls904 import *
def generate(stage='pilot'):
 checkpoint(stage+'_generation_before');t=time.monotonic();cost=read(R/'COST.json');assert cost['label']!='BURST_SIZED';width=cost['pilot_unknown_symbols'];passing=read(R/'HELDOUT.json')['passing_alphabets'];manifest=[]
 for name in ['inputs','sealed_answers','outputs']:(G/f'{stage}_{name}').mkdir(exist_ok=True)
 for i in range(8):
  A=passing[i//4] if len(passing)==2 else passing[0];bid=SETS[A]['P'][i%2];seed=904400000+i;p=plant(A,bid,seed)
  qs=[p,none(A,seed+1000),output759(p,seed+2000) if i%2==0 else uniform(A,seed+3000)]
  for q in qs:
   case=f'pilot_{i}_{q["kind"]}';inp=dict(case=case,A=A,kind=q['kind'],ciphertext=q['ciphertext'],fixed=q['key']['w'][:6-width]+[-1]*width)
   ip=G/f'{stage}_inputs/{case}.json';ap=G/f'{stage}_sealed_answers/{case}.json';write(ip,inp);write(ap,q);manifest.append(dict(case=case,path=str(ip.relative_to(R)),sha256=sha(ip),answer_sha256=sha(ap)))
 write(G/f'{stage}_INPUTS.json',manifest);write(R/'PILOT_INPUT_COMMITMENT.json',dict(rows=manifest,manifest_sha256=sha(G/f'{stage}_INPUTS.json'),rule_sha256=sha(R/'READABILITY.md'),width=width,seed_base=904400000,generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),answers_not_opened_by_evaluator=True))
 charge('stage3_pilot_generation',time.monotonic()-t);checkpoint(stage+'_generation_complete',records=len(manifest),unknown_symbols=width)
def evaluate(stage='pilot'):
 seal=read(R/'PILOT_SEAL.json');manifest=read(G/f'{stage}_INPUTS.json');assert len(seal['outputs'])==len(manifest)==24;assert seal['manifest_sha256']==sha(G/f'{stage}_INPUTS.json');rows=[];t=time.monotonic();physical=load('cohort_physical904',R/'checker898_reused904.py');native=Native(False)
 for m,sr in zip(manifest,seal['outputs']):
  case=m['case'];op=G/f'{stage}_outputs/{case}.json';ap=G/f'{stage}_sealed_answers/{case}.json';assert sha(op)==sr['sha256'] and sha(ap)==m['answer_sha256'];s=read(op);q=read(ap);A=q['A'];k=s['best_key'];pt=s['plaintext'];rule=read(R/'CALIBRATION.json')['rules'][str(A)];correct=0
  if k:
   assert physical.physical(pt,k)==q['ciphertext'] and physical.physical(q['ciphertext'],k,True)==pt,'REENCRYPTION_MISMATCH'
   ft=features(pt,A);assert accepts(ft,rule) and abs(ft['score']-s['score'])<1e-7
  r=dict(case=case,A=A,kind=q['kind'],seed=q['seed'],output_sha256=sha(op),found=s['found'],capped=s['capped'],tested_words=s['tested_words'],seconds=s['seconds']+s['label_filter']['seconds'],word_prunes=s['word_prunes'],reencrypt=k is not None,readable_by_rule=k is not None,full_word_checks=s['full_word_checks'])
  if q['kind']=='PLANT':
   correct=0 if not k else sum(x==y for x,y in zip(sum(pt,[]),sum(q['plaintext'],[])));truth=features(q['plaintext'],A);e=native.evaluate(q['ciphertext'],q['key'],bound=-1e290);assert e['legal'] and e['plaintext']==q['plaintext']
   r.update(correct=correct,exact_plaintext=correct==1027,exact_key=k==q['key'],true_key_rank=1 if k==q['key'] else None,true_score=truth['score'],truth_passes_rule=accepts(truth,rule),ngram_margin=truth['score']-rule['ngram_floor'],word_margin=rule['word_ceiling']-metric(truth,rule['candidate']),equivalence_certified=k is not None,pass_record=not s['capped'] and k is not None and correct==1027)
  else:r['pass_record']=not s['capped'] and k is None
  rows.append(r)
 plants=[r for r in rows if r['kind']=='PLANT'];nulls=[r for r in rows if r['kind']!='PLANT'];np=sum(r['pass_record'] for r in plants);capped=[r for r in nulls if r['capped']];ok=np>=7 and all(r['pass_record'] for r in nulls);label='PILOT_PASSED' if ok else 'NULL_UNRESOLVED' if capped else 'GATE_FAILED'
 out=dict(rows=rows,plant_successes=np,plant_count=8,null_count=16,null_accepted=sum(r['readable_by_rule'] for r in nulls),null_capped=len(capped),pass_pilot=ok,label=label,unknown_keyword_symbols=read(R/'COST.json')['pilot_unknown_symbols'],seconds=seal['seconds'],blinding='Input-only solver process; all24 outputs hash-sealed before evaluator opens any answer. Same executor; procedural separation, no OS-enforced experimenter blindness.')
 write(R/'PILOT.json',out);charge('stage3_pilot_evaluation',time.monotonic()-t);checkpoint('stage3_pilot_complete',label=label,plant_successes=np,null_accepted=out['null_accepted'],null_capped=out['null_capped'])
if __name__=='__main__':generate() if sys.argv[1]=='generate' else evaluate()

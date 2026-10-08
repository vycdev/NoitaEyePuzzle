"""Evaluate only after all four fresh-trial selections have been frozen."""
from collections import Counter
from datetime import datetime,timezone
import hashlib,importlib.util,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];TRIAL=Path(__file__).resolve().parent;OUT=TRIAL/'attempt02'
FROZEN=ROOT/'results/lexical_selection_diagnostic_v1'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def channel(bodies,mapping):
 pools=Counter(mapping); total=0.; ok=True
 for body in bodies:
  last={}
  for label in body:
   ch=mapping[label]; size=pools[ch]; denom=size-(1 if ch in last else 0)
   if label==last.get(ch) or denom<=0:return {'legal':False,'log_probability':None}
   total-=math.log(denom);last[ch]=label
 return {'legal':True,'log_probability':total}
def assess(case,truth,mapping,lexmodel,alphabet):
 bodies=case['ciphertext_bodies']; plain=truth['plain_bodies']; key=truth['key_label_to_plain_character'];decoded=[''.join(alphabet[mapping[x]] for x in b) for b in bodies]
 exactkey=sum(a==b for a,b in zip(mapping,[alphabet.index(c) for c in key]));matches=sum(sum(a==b for a,b in zip(got,want)) for got,want in zip(decoded,plain))
 lexical=sum(lexmodel.score(''.join(alphabet[mapping[x]] for x in b),lexmodel._compiled) for b in bodies)
 chan=channel(bodies,mapping)
 return {'character_matches':matches,'character_accuracy':matches/914,'exact_key_entries':exactkey,'observed_key_entries':83,
  'exact_bodies':sum(a==b for a,b in zip(decoded,plain)),'all_8_bodies_exact':decoded==plain,'full_key_exact':exactkey==83,
  'complete_recovery':decoded==plain and exactkey==83,'physical_recency_legal':chan['legal'],'lexical_log_likelihood':lexical,
  'uniform_recency_log_probability':chan['log_probability'],'lexical_plus_channel':None if not chan['legal'] else lexical+chan['log_probability']}
def main():
 selection=json.loads((OUT/'SELECTION.json').read_bytes());assert selection['status']=='FROZEN_BEFORE_TRUTH_ACCESS'
 started=json.loads((OUT/'STARTED.json').read_bytes())
 for row in selection['source_pins']:assert sha((ROOT/row['path']).read_bytes())==row['sha256'],row['path']
 for case_row in selection['cases']:
  cid=case_row['case_id']
  for typ in ['lexical','baseline','soft']:
   p=OUT/f'{typ}_{cid}.json'; expected=case_row.get(typ+'_record_sha256')
   if expected:assert sha(p.read_bytes())==expected
 save('EVALUATION_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'selection_sha256':sha((OUT/'SELECTION.json').read_bytes()),
  'fixture_sha256':sha((TRIAL/'SOLVER_INPUT.json').read_bytes()),'truth_sha256_expected':json.loads((TRIAL/'PREPARE_RESULT.json').read_bytes())['truth_sha256'],
  'policy':'Evaluate frozen maps and both kernel standalones. No reselection or added candidates after truth access.'})
 spec=importlib.util.spec_from_file_location('lexical',FROZEN/'run.py');lex=importlib.util.module_from_spec(spec);spec.loader.exec_module(lex)
 fixture=json.loads((TRIAL/'SOLVER_INPUT.json').read_bytes());truthraw=(TRIAL/'TRUTH_SEPARATE.json').read_bytes()
 assert sha(truthraw)==json.loads((TRIAL/'PREPARE_RESULT.json').read_bytes())['truth_sha256']
 truths={x['case_id']:x for x in json.loads(truthraw)['cases']}; rows=[]
 for case in fixture['cases']:
  cid=case['case_id']; tr=truths[cid]; alpha=case['alphabet']; lang='en' if cid.startswith('EN') else 'fi'
  probs=json.loads((FROZEN/f'{lang}_token_probabilities.json').read_bytes());lex._compiled=lex.compile_model(probs)
  sr=next(x for x in selection['cases'] if x['case_id']==cid);selected=sr['selected_map']
  primary=assess(case,tr,selected,lex,alpha)
  baseline=json.loads((OUT/f'baseline_{cid}.json').read_bytes())['candidate'];soft=json.loads((OUT/f'soft_{cid}.json').read_bytes())['candidate']
  methods=[]
  for name,record,score in [('baseline_unconstrained',baseline,baseline.get('train_score')),
                            ('soft_unconstrained',soft,soft.get('train_score'))]:
   methods.append({'method':name,'native_quad_entropy_score':score,'metrics':assess(case,tr,record['map'],lex,alpha)})
  legal=soft.get('legal_best')
  if legal is not None:
   if 'snapshot' in legal: legal=legal['snapshot']
   methods.append({'method':'soft_legal_best','native_quad_entropy_score':legal.get('score'),'metrics':assess(case,tr,legal['map'],lex,alpha)})
  rows.append({'case_id':cid,'source_fraction':case['source_fraction'],'selected_lexical_refinement':{'objective':sr['selected_objective'],**primary},
   'standalone_kernels':methods,'input_seeds':{'baseline_and_soft':started['seeds'][started['case_order'].index(cid)]},
   'legal_maps_scored':json.loads((OUT/f'lexical_{cid}.json').read_bytes())['result']['legal_input_maps']})
 result={'status':'EVALUATED_FROZEN_SYNTHETIC_TRIAL','cases':rows,
  'lexical_complete_recovery_cases':sum(x['selected_lexical_refinement']['complete_recovery'] for x in rows),
  'baseline_complete_recovery_cases':sum(next(m for m in x['standalone_kernels'] if m['method']=='baseline_unconstrained')['metrics']['complete_recovery'] for x in rows),
  'soft_legal_complete_recovery_cases':sum(next((m for m in x['standalone_kernels'] if m['method']=='soft_legal_best'),{'metrics':{'complete_recovery':False}})['metrics']['complete_recovery'] for x in rows),
  'selection_unchanged':True,'truth_access_after_selection_freeze':True,
  'scope':'Four fitted synthetic Kalevala controls only, two source fractions in each language. All eight bodies fit the solvers; no held-out ciphertext. Not an Eye-key calibration or evidence about any private/ninth ciphertext.'}
 save('EVALUATION_RESULT.json',result);save('EVALUATION_COMPLETION.json',{'utc':datetime.now(timezone.utc).isoformat(),'status':result['status'],'result_sha256':sha((OUT/'EVALUATION_RESULT.json').read_bytes())})
 print(json.dumps({'status':result['status'],'lexical_complete_recovery_cases':result['lexical_complete_recovery_cases'],'baseline_complete_recovery_cases':result['baseline_complete_recovery_cases'],'soft_legal_complete_recovery_cases':result['soft_legal_complete_recovery_cases'],'cases':[{'case_id':x['case_id'],'lexical_accuracy':x['selected_lexical_refinement']['character_accuracy'],'key_entries':x['selected_lexical_refinement']['exact_key_entries']} for x in rows]}))
if __name__=='__main__':main()

"""Truth-opening evaluator. Only reads truth after frozen all-case selection exists."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
CASES=['EN_725','EN_925','FI_725','FI_925']
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def evaluate_selected(case,selected,truth_case):
 if selected is None:return {'status':'UNKNOWN_NO_SELECTION'}
 key=truth_case['key_label_to_plain_character'];alphabet=case['alphabet'];m=selected['map']
 if len(m)!=len(alphabet) or any(type(v) is not int or not 0<=v<len(alphabet) for v in m):raise ValueError('Selected map has invalid label/domain encoding.')
 selected_chars=[alphabet[v] for v in m]
 truth_chars=[key[str(i)] if str(i) in key else key[i] for i in range(len(m))]
 exact_entries=sum(a==b for a,b in zip(selected_chars,truth_chars))
 decoded=[''.join(selected_chars[q] for q in body) for body in case['ciphertext_bodies']]
 gold=truth_case['plain_bodies'];body_exact=[a==b for a,b in zip(decoded,gold)]
 return {'status':'EVALUATED','selected_map_exact':len(m)==len(truth_chars) and exact_entries==len(m),'exact_key_entries':exact_entries,'key_entry_count':len(truth_chars),'exact_characters':exact_entries,'character_count':len(truth_chars),'character_accuracy':exact_entries/len(truth_chars) if truth_chars else None,'decoded_bodies':decoded,'truth_bodies':gold,'exact_body_count':sum(body_exact),'body_count':len(gold),'decoded_text_exact':decoded==gold,'selected_objective':selected['joint_score']}
def main():
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument('--review',required=True);ap.add_argument('--go',required=True);args=ap.parse_args()
 # Verify root/reviewer approval and pinned source before selection or truth is opened.
 sys_path=OUT/'run.py'
 import run
 started=run.checked_started()
 rp=Path(args.review);gp=Path(args.go)
 if not rp.is_absolute():rp=(ROOT/rp).resolve()
 if not gp.is_absolute():gp=(ROOT/gp).resolve()
 if rp.relative_to(ROOT).as_posix()!=started['review_path'] or gp.relative_to(ROOT).as_posix()!=started['go_path']:raise RuntimeError('Evaluator review/GO paths differ from frozen STARTED pins.')
 selection_path=OUT/'SELECTION.json';seal_path=OUT/'SELECTION_FREEZE.json'
 if not selection_path.exists() or not seal_path.exists():raise RuntimeError('Selection is not frozen; truth remains closed.')
 seal=json.loads(seal_path.read_bytes());selection_raw=selection_path.read_bytes();selection=json.loads(selection_raw)
 if seal.get('status')!='FROZEN' or seal.get('selection_sha256')!=sha(selection_raw):raise RuntimeError('Selection freeze hash does not match; truth remains closed.')
 if selection.get('status') not in ('FROZEN_BEFORE_TRUTH_ACCESS','FROZEN_WITH_UNKNOWN_CASES') or selection.get('truth_access') is not False:raise RuntimeError('Invalid selection freeze; truth remains closed.')
 # This is the first and only truth read in this workflow.
 truth_raw=(OUT/'TRUTH_SEPARATE.json').read_bytes();prepare=json.loads((OUT/'PREPARE_RESULT.json').read_bytes())
 if sha(truth_raw)!=prepare.get('truth_sha256'):raise RuntimeError('Generated truth hash differs from pre-write integrity hash.')
 truth=json.loads(truth_raw);truth_by={x['case_id']:x for x in truth['cases']};solver=json.loads((OUT/'SOLVER_INPUT.json').read_bytes());case_by={x['case_id']:x for x in solver['cases']};rows=[]
 for cid in CASES:
  c=next(x for x in selection['cases'] if x['case_id']==cid);chosen=c.get('selected');t=truth_by[cid]
  row=evaluate_selected(case_by[cid],chosen,t);row.update({'case_id':cid,'candidate_status':c['completion'],'truth_opened_after_frozen_selection':True});rows.append(row)
 save('EVALUATION_RESULT.json',{'status':'COMPLETE','utc':datetime.now(timezone.utc).isoformat(),'selection_sha256':sha(selection_path.read_bytes()),'truth_sha256':sha(truth_raw),'cases':rows,'all_eight_bodies_fitted':True,'holdout':False,'interpretation':'Synthetic recovery calibration only; results do not establish an independent holdout or actual-data proof.'})
 print(json.dumps({'status':'COMPLETE','exact_maps':sum(r.get('selected_map_exact',False) for r in rows),'evaluated':sum(r['status']=='EVALUATED' for r in rows)}))
if __name__=='__main__':main()

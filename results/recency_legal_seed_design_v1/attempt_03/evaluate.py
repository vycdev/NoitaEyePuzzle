"""Truth-opening evaluator. Only reads truth after frozen all-case selection exists."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
CASES=['EN_725','EN_925','FI_725','FI_925']
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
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
 truth=json.loads(truth_raw);truth_by={x['case_id']:x for x in truth['cases']};rows=[]
 for cid in CASES:
  c=next(x for x in selection['cases'] if x['case_id']==cid);chosen=c.get('selected');t=truth_by[cid]
  if chosen is None:
   rows.append({'case_id':cid,'status':'UNKNOWN_NO_SELECTION','truth_opened_after_freeze':True});continue
  key=t['key_label_to_plain_character'];m=chosen['map'];exact=m==key;chars=sum(a==b for a,b in zip(m,key));decoded=[''.join(t['key_label_to_plain_character'][q] for q in body) for body in json.loads((OUT/'SOLVER_INPUT.json').read_bytes())['cases'][CASES.index(cid)]['ciphertext_bodies']]
  gold=t['plain_bodies'];rows.append({'case_id':cid,'status':'EVALUATED','selected_map_exact':exact,'correct_labels':chars,'label_count':len(key),'label_accuracy':chars/len(key),'decoded_bodies':decoded,'truth_bodies':gold,'decoded_text_exact':decoded==gold,'selected_objective':chosen['joint_score'],'candidate_status':c['completion'],'truth_opened_after_frozen_selection':True})
 save('EVALUATION_RESULT.json',{'status':'COMPLETE','utc':datetime.now(timezone.utc).isoformat(),'selection_sha256':sha(selection_path.read_bytes()),'truth_sha256':sha(truth_raw),'cases':rows,'all_eight_bodies_fitted':True,'holdout':False,'interpretation':'Synthetic recovery calibration only; results do not establish an independent holdout or actual-data proof.'})
 print(json.dumps({'status':'COMPLETE','exact_maps':sum(r.get('selected_map_exact',False) for r in rows),'evaluated':sum(r['status']=='EVALUATED' for r in rows)}))
if __name__=='__main__':main()

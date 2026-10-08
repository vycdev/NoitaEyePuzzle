"""Truth-opening evaluator. Only reads truth after frozen all-case selection exists."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
CASES=['EN_725','EN_925','FI_725','FI_925']
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def evaluate_selected(case, selected, truth_case):
    if selected is None:
        return {'status': 'UNKNOWN_NO_SELECTION'}
    alphabet = case['alphabet']
    key = truth_case['key_label_to_plain_character']
    if not isinstance(key, list) or any(c not in alphabet for c in key):
        raise ValueError('Truth must contain one alphabet character per ciphertext label.')
    mapping = selected['map']
    if len(mapping) != len(key) or any(type(v) is not int or not 0 <= v < len(alphabet) for v in mapping):
        raise ValueError('Selected map must cover ciphertext labels with plaintext alphabet indices.')
    bodies = case['ciphertext_bodies']
    gold = truth_case['plain_bodies']
    if len(bodies) != len(gold) or any(len(b) != len(g) for b, g in zip(bodies, gold)):
        raise ValueError('Truth and ciphertext body dimensions differ.')
    if any(type(q) is not int or not 0 <= q < len(mapping) for b in bodies for q in b):
        raise ValueError('Ciphertext label is outside the key.')
    selected_chars = [alphabet[v] for v in mapping]
    decoded = [''.join(selected_chars[q] for q in body) for body in bodies]
    key_matches = sum(a == b for a, b in zip(selected_chars, key))
    char_matches = sum(a == b for body, target in zip(decoded, gold) for a, b in zip(body, target))
    char_count = sum(map(len, gold))
    exact_bodies = sum(body == target for body, target in zip(decoded, gold))
    return {
        'status': 'EVALUATED',
        'selected_map_exact': key_matches == len(key),
        'exact_key_entries': key_matches,
        'key_entry_count': len(key),
        'key_accuracy': key_matches / len(key) if key else None,
        'exact_characters': char_matches,
        'character_count': char_count,
        'character_accuracy': char_matches / char_count if char_count else None,
        'decoded_bodies': decoded,
        'truth_bodies': gold,
        'exact_body_count': exact_bodies,
        'body_count': len(gold),
        'decoded_text_exact': decoded == gold,
        'selected_objective': selected.get('joint_score')
    }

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

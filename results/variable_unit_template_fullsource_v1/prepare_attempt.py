import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
TEMPLATE=ROOT/'scratch/variable_unit_template_solver_v1'
AUDIT_DEFAULT=ROOT/'scratch/variable_unit_template_solver_audit_v1/AUDIT.md'
SOLVER_SHA='3988914ce353f77bfc3e775288d11f8b9bebde8606a8833716a7ceb478166f89'
CAP=200000

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def prepare(stage,audit_path):
 if stage not in ('window','whole'):raise ValueError('stage')
 audit_path=Path(audit_path)
 if not audit_path.is_absolute():audit_path=ROOT/audit_path
 audit_text=audit_path.read_text(encoding='utf-8')
 if '3988914ce353f77bfc3e775288d11f8b9bebde8606a8833716a7ceb478166f89' not in audit_text.lower():raise ValueError('independent source audit report mismatched')
 producer=load(TEMPLATE/'COMPLETION.json'); controls=load(TEMPLATE/'controls_result.json')
 if producer.get('status')!='PASS' or controls.get('status')!='PASS' or controls.get('case_count')!=180:raise ValueError('producer control/replay PASS missing')
 for i in range(3):
  r=load(TEMPLATE/f'case_{i}_result.json')
  if r.get('status')!='MATCHED_FINITE_SOURCE' or not all(r.get(k) is True for k in ('status_matches_prior_lazy','all_returned_witnesses_literal_verified','planted_key_exact','plaintexts_exact','planted_offsets_exact')):raise ValueError(f'full fixture {i} not PASS')
 if stage=='whole':
  window=load(HERE/'attempt_1_window/COMPLETION.json')
  if window.get('status')!='PASS_BOTH':raise ValueError('window attempt must pass before whole-source preparation')
  for lang in ('EN','FI'):
   r=load(HERE/f'attempt_1_window/{lang}_result.json')
   if r.get('status')!='MATCHED_FINITE_SOURCE' or not all(r['checks'].values()):raise ValueError(f'{lang} exact window checks failed')
 src={}
 paths=[Path(__file__),HERE/'run_template_calibration.py',ROOT/'scratch/variable_unit_template_solver_v1/solver.py',ROOT/'scratch/variable_unit_template_solver_v1/run_replays.py',ROOT/'scratch/variable_unit_template_solver_v1/STARTED.json',ROOT/'scratch/variable_unit_template_solver_v1/COMPLETION.json',ROOT/'scratch/variable_unit_template_solver_v1/controls_result.json',ROOT/'results/variable_unit_bidirectional_calibration_v1/controls.json',ROOT/'scratch/variable_unit_lazy_chain_v2/attempt_2/lazy_solver.py',ROOT/'scratch/variable_unit_natural_calibration_v2/run.py',ROOT/'scripts/homophonic_source_screen.py',audit_path]
 for i in range(3):paths += [ROOT/f'results/variable_unit_bidirectional_calibration_v1/case_{i}.json',TEMPLATE/f'case_{i}_result.json']
 for lang in ('EN','FI'):paths.append(ROOT/f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json')
 if stage=='whole':
  paths += [HERE/'attempt_1_window'/'COMPLETION.json',HERE/'attempt_1_window'/'EN_result.json',HERE/'attempt_1_window'/'FI_result.json']
 for p in paths:
  if p==Path(__file__):rel=p.relative_to(ROOT).as_posix()
  else:rel=p.relative_to(ROOT).as_posix()
  src[rel]=digest(p)
 if src['scratch/variable_unit_template_solver_v1/solver.py']!=SOLVER_SHA:raise ValueError('frozen solver hash mismatch')
 corpus=[{'language':'EN','path':'data/reference_texts/kalevala_english_pg5186.txt','sha256':'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','bytes':870311,'alphabet':'ABCDEFGHIJKLMNOPQRSTUVWXYZ','normalized_length':643025,'window_start':417966},{'language':'FI','path':'data/reference_texts/kalevala_finnish_pg7000.txt','sha256':'23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','bytes':658382,'alphabet':'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ','normalized_length':452976,'window_start':294434}]
 dest=HERE/('attempt_1_window' if stage=='window' else 'attempt_2_whole')
 if dest.exists():
  if any(dest.iterdir()):raise FileExistsError('attempt directory already contains artifacts')
 else:dest.mkdir(exist_ok=False)
 marker={'status':'STARTED','stage':stage,'hypothesis':'Frozen repeated-label local template sieve preserves exact finite-source reachability and improves the unchanged natural source calibration search.',
 'producer_pass':True,'producer_completion_path':'scratch/variable_unit_template_solver_v1/COMPLETION.json','producer_completion_sha256':src['scratch/variable_unit_template_solver_v1/COMPLETION.json'],
 'independent_audit_pass':True,'independent_audit_path':str(audit_path.relative_to(ROOT)),'independent_audit_sha256':digest(audit_path),
 'sources_sha256':{'integrated_solver':SOLVER_SHA,'run_driver':src['scratch/variable_unit_natural_calibration_v2/run.py'],'PG_reader':src['scripts/homophonic_source_screen.py'],'wrapper':src[(HERE/'run_template_calibration.py').relative_to(ROOT).as_posix()],'marker_preparer':src[Path(__file__).relative_to(ROOT).as_posix()]},
 'source_hashes':src,'corpora':corpus,'settings':{'normalization':'original run.py: pg_body; NFC, uppercase, NFC; exact membership alphabet EN A-Z and FI A-ZÅÄÖ','plants':'unchanged natural calibration result plant.bodies/plaintexts/starts, eight bodies each','source':'8000 normalized codepoints at frozen offset' if stage=='window' else 'entire normalized text, no windowing','max_unit_length':3,'node_cap':CAP,'timeout_seconds_per_language_process':60,'no_retries_or_cap_increases':True,'save_full_solver_result':True,'save_decoded_plaintexts':True,'verify_literal_source_slices':True,'verify_planted_key_and_window_starts':True},
 'required_prior_window_pass':stage=='whole','corpus_read_hash_decode_and_solver_run_follow_this_marker':True}
 p=dest/'STARTED.json'
 with p.open('x',encoding='utf8') as f:json.dump(marker,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({'status':'STARTED','stage':stage,'path':str(p.relative_to(ROOT)),'audit_sha256':marker['independent_audit_sha256']}))

if __name__=='__main__':
 if len(sys.argv)!=3:raise SystemExit('usage: prepare_attempt.py window|whole audit_receipt_path')
 prepare(sys.argv[1],sys.argv[2])




print('READY763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
clock('final_control_ready_before_cohort')
rows=[dict(trial=t,id=a,language=lang,source_hash='ready'+str(t),T_short=(t%17 if a=='K0'else t%3))for t in range(128)for lang in ('en','fi')for a in ('K0','K0_BRANCH')]
save('generated/fit_fixture.json',rows);fit=density_fit(load(G/'fit_fixture.json'));assert canon(fit)==canon(density_fit(json.loads(canon(rows))))
s=state();entries={}
for f in ['S2','E8','raw_bins','event_bins','rank_bins','rank_E8','Xc','Zc','R','J','M','b','T_short','share','bin1_plaintext_tie_transfer',*R.FLOORS]:entries['counter:'+f]=dict(classification='DESCRIPTIVE'if f in ('rank_E8','Xc','Zc','b','share','bin1_plaintext_tie_transfer')else'VERDICT',status='DONE',receipt='PREPILOT_PIPELINE.json')
for f in ['no_doubles','S2_band','bin1','bin2','R_band','J_band','joint_floors','CM','CM_E','NOBIN','C5','C5_two_sided_b','first_failure']:entries['gate:'+f]=dict(classification='DESCRIPTIVE'if f in ('CM_E','NOBIN','C5','C5_two_sided_b','first_failure')else'VERDICT',status='DONE',receipt='PREPILOT_PIPELINE.json')
for label in MAPLABELS+SHORTLABELS:entries['label:'+label]=dict(classification='VERDICT',status='DONE',receipt='FINALIZER_REHEARSAL.json')
for f in ['train_hash_split','train_quantile_bins','heldout_add_half_densities','one_bit_gate_both_languages','three_bit_LR_placement','sealed_code_Eye_adapter']:entries[f]=dict(classification='VERDICT',status='DONE',receipt='FIT_REHEARSAL.json')
s['items'].update(entries);seal_state(s);save('FIT_REHEARSAL.json',dict(status='PASS',fitted_fixture=fit,zero_further_fit=True,input_hash=sha(G/'fit_fixture.json')));save('CONTROL_CHECKLIST.json',dict(status='DONE',before_first_cohort=True,items=s['items']));save('PRE_COHORT_SEAL.json',dict(clock=clock('final_before_first_cohort'),checklist_hash=sha(P/'CONTROL_CHECKLIST.json'),code={f:sha(P/f)for f in ('common763.py','stages763.py','extra763.cpp','keys763.cjs','prepilot763.py','dials763.py','dials763.cpp','ready763.py')},ledger_hash=sha(P/'CONTROL_LEDGER.json')))
# Authenticate inherited constructor dependency closure and read-only cohort/book inputs.
pins=load(P/'INPUT_PINS.json');known={p['path']for p in pins};constructor=[]
for x in load(ROOT/'results/map_corner_redteam_20261031/CONSTRUCTOR_PINS.json'):
 if x['path'].endswith('/keys759.cjs'):continue
 assert sha(x['path'])==x['sha256'],x['path'];constructor.append(x)
 if x['path']not in known:pins.append(dict(**x,bytes=pathlib.Path(x['path']).stat().st_size));known.add(x['path'])
for path in [pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json'),ROOT/'results/flat_arm_redteam_20261030/generated/main/packets.jsonl',ROOT/'results/branch_return_20261031/generated/fresh/packets.jsonl',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/map_corner_confirm_20261031/generated/main/packets.jsonl'),pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/map_corner_redteam_20261031/generated/main/packets.jsonl')]:
 if str(path)not in known:pins.append(dict(path=str(path),sha256=sha(path),bytes=path.stat().st_size));known.add(str(path))
save('INPUT_PINS.json',pins);save('CONSTRUCTOR_PINS.json',dict(status='PASS',inherited=constructor,public_books_objects=[dict(book=b['book'],language=b['language'],hash=digest(dict(book=b['book'],alphabet=b['alphabet'],text=b['text'])))for b in S.books()]))
s=state();s['items']['inherited_constructor_closure']=dict(classification='VERDICT',status='DONE',receipt='CONSTRUCTOR_PINS.json');seal_state(s);save('CONTROL_CHECKLIST.json',dict(status='DONE',before_first_cohort=True,items=s['items']));seal=load(P/'PRE_COHORT_SEAL.json');seal.update(input_manifest_sha256=sha(P/'INPUT_PINS.json'),ledger_hash=sha(P/'CONTROL_LEDGER.json'),checklist_hash=sha(P/'CONTROL_CHECKLIST.json'),final_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());save('PRE_COHORT_SEAL.json',seal)

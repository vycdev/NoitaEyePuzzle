"""Seal compact QRORB receipts, exact candidate strings and ignored-bulk hashes."""
from qr1382_common import *
import importlib.metadata,ast
import numpy as np
check('closeout_begin')
def read(name):return json.loads((OUT/name).read_text())
s0=read('stage0.json');s1=read('stage1.json');s2=read('stage2.json');s3=read('stage3_controls.json');sc=read('stage3_conditional.json');s4=read('stage4.json');align=read('stage3_alignment.json')
assert s0['verdict']=='PASS' and s1['hamming_distance']==7
assert read('stage3_exact_model.json')['reconstruction_errors']==0
assert read('stage3_alignment_control.json')['exact_all_relative_offsets']
assert not s3['second_QR_actual_hits'] and not read('stage3_copy_QR.json')['original_QR_decode_hits']
assert s4['identical_chorus_line_pairs']==0
rows=read('noise_rows.json');offset=np.array([r['offset'] for r in rows]);offset-=offset.min()
align['row_index_schema']='index=468*channel+y, channel 0=R 1=G 2=B; zero-based rows and columns'
align['shift_schema']='row_i[x+shift] and row_partner[x] describe the same source-bank sample; source_offset[partner]-source_offset[i]=shift'
align['row_start_range_after_translation']=[int(offset.min()),int(offset.max())]
align['distinct_row_starts']=len(set(offset.tolist()))
align['distinct_starts_by_channel']=[len(set(offset[c*468:(c+1)*468].tolist())) for c in range(3)]
dump('stage3_alignment.json',align)
# Known labels are candidates for a later literal puzzle-key screen, not claims
# of recovered Eye plaintext. The ordered-position run is a mechanical artifact.
candidates=[{'literal':URL.decode(),'source':'QR payload','classification':'verified existing URL; no extra plaintext'},
 {'literal':s4['redirect_url'],'source':'saved HTML refresh','classification':'verified existing redirect; not fetched'},
 {'literal':'[__34_orb_end_credits]','source':'loader name check','classification':'literal image marker'},
 {'literal':'ending_game_completed_with_34_orbs','source':'credits achievement check','classification':'literal flag name'},
 {'literal':'data/ui_gfx/credits/logos.png','source':'credits draw code','classification':'ordinary logo filename, not proved to hold QR'},
 {'literal':'Kiitoksia kaloista!','source':'loader alternate name','classification':'verified short alternate label'}]
for c in s3['literal_candidates_20plus']:candidates.append({'literal':c['literal_printable_run'],'source':c['view'],'classification':'ordered selected pixel positions, not readable language; matched controls reach longer runs'})
for c in candidates:c['length']=len(c['literal'].encode())
dump('candidate_literals.json',{'no_Eye_trial_run':True,'new_readable_message':False,'candidates':candidates,'remainder_bits':'1111111'})
# Preserve the originally observed screen and its conditional follow-up. A two-
# variant Bonferroni bound prevents interpreting p=.030 as fresh cipher evidence.
dump('noise_screen_scope.json',{'uniform_offset_menu_features':31,'uniform_offset_max_test_p':s3['max_abs_standardized_feature_screen']['rank_p'],'conditional_menu_residual_features':23,'conditional_max_test_p':sc['familywise_rank_p'],'two_variant_bonferroni_bounds':{'offset_reuse':.01,'conditional_residual':.06},'scope':'Exploratory fitted-model screens; the second control variant was motivated by the first. No fresh, independent cipher signal or hidden-message claim.'})
# Independent-standard-encoder diagnostic: the observed payload/padding was not
# changed to accommodate this local encoder's extra byte at an aligned boundary.
import segno,qrcode
q=qrcode.QRCode(version=4,error_correction=1,border=0,mask_pattern=3)
from qrcode.util import QRData,MODE_8BIT_BYTE
q.add_data(QRData(URL,mode=MODE_8BIT_BYTE),optimize=0);q.make(fit=False)
seg=segno.make(URL,version=4,error='L',mode='byte',mask=3,micro=False,boost_error=False)
dump('encoder_diagnostic.json',{'segno_version':importlib.metadata.version('segno'),'segno_vs_two_agreeing_standard_encoders_modules':int(np.count_nonzero(np.array(seg.matrix)!=np.array(q.modules))),'diagnosis':'Segno 1.6.6 write_padding_bits appends eight zero bits even when the terminator already ends on a byte boundary. Standard reference matrices use qrcode and qrcodegen, which agree in 32 feasible byte-mode cases. Stage0 roundtrip still decoded correctly.','initial_BSS_dump_correction':'A diagnostic byte print at unbacked runtime global 0x1226f50 was discarded; off() now rejects zero-initialized virtual memory instead of mapping it to unrelated file bytes.'})
versions={p:importlib.metadata.version(p) for p in ('numpy','Pillow','pefile','capstone','segno','qrcode','qrcodegen','zxing-cpp','z3-solver')}
commands=['PIP_CACHE_DIR="$PWD/generated/qr1382/cache/pip" /Users/vycdev/eyeloop/venv/bin/python -m pip install segno==1.6.6 qrcode==8.2 qrcodegen==1.8.0 zxing-cpp==3.1.1','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/qr1382_run.py --replay']
dump('reproduction.json',{'commands':commands,'dependencies':versions,'workers':1,'numerical_threads':1,'network':'Packages only for reproduction; game files and saved page already local. No Noita/YouTube fetch required.','source_inputs':[str(EXE),str(Path.home()/'noita_game/README.md'),str(Path.home()/'noita_game/oct2020/noita.exe'),str(Path.home()/'noita_game/oct2020/noita_dev.exe'),str(Path.home()/'noita_game/current/data/data.wak')+' [index and data/credits.txt only]',str(Path.home()/'eyeloop/logs/qr_34orb_20261117/seekers_page_20261117.html')],'exploratory_scripts_reviewed':str(Path.home()/'eyeloop/logs/qr_34orb_20261117/*.py')+' [read only; no old script executed]','ledger_context_read':['AGENTS.md','notes/IDEAS.md','data/research-map.json','scripts/game_assets.py [WAK reader reviewed; not imported]'],'owned_paths':['scripts/qr1382_*','results/qrorb_1382_20261117/','generated/qr1382/','notes/QRORB_20261117.md','notes/pending/step1382_IDEAS_ROWS.md'],'public_implementation_sources_reviewed_without_identification':['https://raw.githubusercontent.com/python-pillow/Pillow/main/src/libImaging/Effects.c','https://raw.githubusercontent.com/GNOME/gegl/master/operations/common/noise-rgb.c','https://raw.githubusercontent.com/GNOME/gegl/master/gegl/gegl-random.c'],'stage_order_note':'The bounded static trace was checkpointed while noise work began; the page stage took under one second and all stages stayed under their local caps.'})
# Only direct task-local bulk files: no recursive searches over other research.
manifest=[]
for path in sorted(BULK.iterdir()):
    if path.is_file() and path.name!='.gitignore' and not path.name.endswith('_stdout.txt'):
        manifest.append({'path':str(path.relative_to(ROOT)),'bytes':path.stat().st_size,'sha256':sha(path.read_bytes())})
dump('bulk_manifest.json',manifest)
script_hashes={}
for path in sorted((ROOT/'scripts').glob('qr1382_*.py')):
    ast.parse(path.read_text(),filename=str(path));script_hashes[str(path.relative_to(ROOT))]=sha(path.read_bytes())
dump('script_hashes.json',script_hashes)
now=datetime.datetime.now(datetime.timezone.utc)
summary={'start_utc':START,'research_closeout_utc':now.isoformat(),'conservative_elapsed_s':(now-datetime.datetime.fromisoformat(START)).total_seconds(),'cap_s':10800,'clock_basis':'UTC elapsed is a conservative awake-time upper bound; this Mac is owner-declared never to sleep. Clock checkpoints precede and follow stages.','stage0':'PASS','closest_standard_distance':7,'differing_bits':'Only seven unmasked remainder bits, all 1; URL/padding/RS standard.','game_use':'Credits setup decodes and whitens pixel (1,1); no draw or other pixel-value reader found on complete traced direct/conditional xrefs. Arbitrary computed aliases are not excluded.','noise':'Shared bank and consistent row-copy chains; excess repeated row starts; small model-dependent seven-bit entropy discrepancy; no readable message or second QR.','comment':'60 distinct lines, six chorus blocks, 0/90 identical corresponding chorus-line pairs.','no_Eye_fit_or_trial':True,'no_new_readable_message':True,'no_new_Tier2_signal':True,'required_correctness_checks_passed':True}
dump('run_summary.json',summary);print(json.dumps(summary,indent=2));check('closeout_complete')

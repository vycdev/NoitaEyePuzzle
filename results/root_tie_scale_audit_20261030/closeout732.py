from run732 import *
import platform

def closeout():
 clock('closeout_before');records=[json.loads(line) for line in (ROOT/'CLOCK.jsonl').read_text().splitlines()];times={}
 for name,beg,end,cap in [('stage1','stage1_authentication_before','stage1_complete',2400),('stage2','stage2_controls_before','stage2_complete',2400),('stage3','stage3_pilot_before','stage3_complete',1800),('stage4','stage4_main_before','stage4_complete',3000),('stage5','stage5_wide_before','stage5_complete',2400)]:
  bs=[r['awake_seconds'] for r in records if r['stage']==beg];es=[r['awake_seconds'] for r in records if r['stage']==end];elapsed=max(es)-min(bs);times[name]=dict(seconds=elapsed,cap_seconds=cap,within_cap=elapsed<=cap);assert elapsed<=cap,(name,elapsed,cap)
 save('STAGE_TIMINGS.json',dict(stages=times,reserve_seconds=1500,checkpoint=clock('all_stage_caps_checked')))
 original_notes=['notes/LANGUAGE_PRIOR_TIE_CEILING_N9_20261030.md','notes/LANGUAGE_PRIOR_N9_CALIBRATION_FAST_20261030.md','notes/LANGUAGE_PRIOR_RUNG_C_V2_N9_20261030.md','notes/LANGUAGE_PRIOR_TIEBREAK_CONDITIONAL_N7_20261030.md','notes/LANGUAGE_PRIOR_N9_CALIBRATION_20261030.md','AGENTS.md']
 save('READING_PINS.json',dict(files=[dict(path=f,sha256=digest(REPO/f)) for f in original_notes],exposure='All716 and613 content and outcomes before freeze; source hypothesis posthoc;547/531/448 scoped notes also read. Forbidden running714/715/720/723/724/725/726 not read.',answer_scope='Only manifest-listed613/547/531 synthetic packets explicitly required by this task and own732 packets. Public book sources only otherwise. No Eye input or private fixture.'))
 save('ENVIRONMENT.json',dict(python=sys.version,executable=sys.executable,platform=platform.platform(),machine=platform.machine(),numpy=np.__version__,numerical_thread_limits={k:os.environ.get(k) for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS')},workers=1,temp_directory=os.environ['TMPDIR'],packages_installed=[]))
 save('FINAL_CODE_PINS.json',dict(files={p.name:digest(p) for p in ROOT.iterdir() if p.suffix in ('.py','.cpp')},generated_binary=digest(ROOT/'generated/enumerate732'),brute_binary=digest(ROOT/'generated/brute732')))
 manifest=[]
 for p in sorted((ROOT/'generated').rglob('*')):
  if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)))
 save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(r['bytes'] for r in manifest),regeneration='REPRODUCE.md; raw packets via run732.make_packet with exact arguments in*_ROWS.json; native catalogues via enumerate_packet; prose via prose732.py prepare/run',checkpoint=clock('bulk_manifest_complete')))
 assert read('FINAL_VALIDATION.json')['status']=='PASS' and read('TABLE_REBUILD.json')['status']=='PASS' and read('REPORT_REBUILD.json')['status']=='PASS'
 assert read('STAGE4.json')['verdict']==verdict(read('STAGE4.json')['verdict_data'])
 save('CLOSEOUT_CHECKS.json',dict(status='PASS',scientific_verdict=read('STAGE4.json')['verdict'],all_required_controls=len(read('CONTROL_CHECKLIST.json')['receipts']),all_stage_caps=True,all_new_packets=len(read('PILOT_ROWS.json')['rows'])+len(read('MAIN_ROWS.json')['rows'])+len(read('WIDE_ROWS.json')['rows']),readable_cipher_plaintext=False,gate_credit=False,weights='none',owned_paths=['results/root_tie_scale_audit_20261030/','notes/ROOT_TIE_SCALE_AUDIT_20261030.md','notes/pending/step732_IDEAS_ROWS.md'],checkpoint=clock('delivery_ready')))
 print(canonical(read('CLOSEOUT_CHECKS.json')),flush=True)

if __name__=='__main__':closeout()

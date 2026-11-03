"""Path-only942 host: offline books, independently collected gates, one-shot Eye."""
from a30q954_common import *
import argparse,shutil,urllib.request
c=bootstrap()
import a30_speed942_native as native
import a30_speed942_longjob as job
import a30_speed942_jobcollect as collector
import a30_speed942_eye as eye
import a30_speed942_generator as gen
import a30_speed942_builder as builder
import a30_speed942_collect as physical
EYE_PATH='results/joint_labelprop_20261102/M62D/generated/EYE_INPUT.json'
EYE_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RULES=['H3','H2','B3','T1','B2']
def pins():
 rows=[];files={}
 for rule in c.RULES:
  p=c.R/f'PACKAGE_FREEZE_{rule}_R2.json';z=read(p);assert len(z['files'])==51
  for f,h in z['files'].items():assert sha(ROOT/f)==h,('PIN',f)
  assert sha(c.R/f'PACKAGE_FREEZE_{rule}.json')==sha(p)
  rows.append(dict(rule=rule,package=str(p.relative_to(ROOT)),sha256=sha(p),file_pins=51));files.update(z['files'])
 more=['notes/ENGINE_REDTEAM_20261102.md','notes/MARATHON62_20261102.md','results/joint_labelprop_20261102/STAGE_G/L1_OFFLINE_PROTOCOL.json','results/joint_labelprop_20261102/STAGE_G/L1_OFFLINE_FREEZE.json','results/joint_labelprop_20261102/STAGE_G/L1_COLLECTOR.json','results/joint_labelprop_20261102/STAGE_G/L1_EYE_RESULT.json','results/joint_labelprop_20261102/STAGE_G/L1_EYE_FREEZE.json','scripts/m62_models.py','scripts/m62_native.cpp','scripts/m62_nulls.py','scripts/m62_null_kernel.cpp','scripts/m62_null_detect.cpp','scripts/m62d948_models.py','scripts/m62d948_native.cpp','scripts/m62d948_gate.py']
 for f in more:files[f]=sha(ROOT/f)
 assert read(ROOT/more[4])['gate_pass']
 write(R/'PINS.json',dict(packages=rows,files=files,framed_packet_sha256=EYE_SHA,Eye_not_read=True))
 write(R/'START.json',dict(start_utc=START.isoformat(),awake_cap_seconds=12600,machine_cap_seconds=8400,max_workers=2,owned_paths=['scripts/a30q954_*','scripts/m62a30954_*','results/a30_queue_954_20261103/','results/m62_a30_20261103/','notes/A30_QUEUE_M62A30_20261103.md','notes/pending/step954_IDEAS_ROWS.md'],inherited_seeds='Frozen942seeds retained exactly; new experiments954xxxxxx'))
 clock('stage0_pins_checkpoint',package_pins=306)
def offline(rule):
 clock(rule+'_offline_before');t=time.monotonic();job.verify(rule);cfg=read(c.R/f'GATE_CONFIG_{rule}.json')
 # Exact public bytes may be copied read-only from a completed local942/948 run.
 for bid in cfg['book_hashes']:
  for name in [f'pg{bid}.txt',f'text{bid}.txt']:
   target=G/'books'/name
   if not target.exists():
    candidates=[ROOT/'results/a30_speed_20261102/generated/books'/name,ROOT/'results/joint_labelprop_20261102/generated/L1_RUNTIME/books'/name,ROOT/'results/a30_legal_gate_20261102/generated/books'/name,ROOT/'results/a30_legal_rules4_20261102/generated/books'/name]
    for source in candidates:
     if source.exists():shutil.copyfile(source,target);break
 job.ensure_runtime(cfg)
 assert all(m.G==G for m in [c,native,job,gen,builder,eye])
 files={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'scripts/a30q954_common.py',ROOT/'scripts/a30q954_run.py',c.R/f'PACKAGE_FREEZE_{rule}_R2.json']}
 runtime=[G/'engine.dylib',G/'counter.dylib',G/'RUNTIME_BUILD.json']+[G/'books'/f'{stem}{bid}.txt'for bid in cfg['book_hashes']for stem in ['pg','text']]
 z=dict(rule=rule,label='OFFLINE_RUNTIME_READY',files=files,runtime_files={str(p.relative_to(ROOT)):sha(p)for p in runtime},scientific_changes=False,delivery='Only generated path relocated; original942 prepare/run/collect called directly; all51 package pins unchanged',books=cfg['book_hashes'],no_cases_generated=not(G/f'gate_{rule}/MANIFEST.json').exists(),network_disabled_during_execution=True)
 write(R/f'OFFLINE_FREEZE_{rule}.json',z);charge(rule+'_offline',time.monotonic()-t);clock(rule+'_offline_checkpoint')
 commit_push('Freeze step954 '+rule+' offline A30 R2 runtime',['scripts/a30q954_common.py','scripts/a30q954_run.py',str(R.relative_to(ROOT))])
def checkfreeze(rule):
 z=read(R/f'OFFLINE_FREEZE_{rule}.json')
 for k in ['files','runtime_files']:
  for f,h in z[k].items():assert sha(ROOT/f)==h,('OFFLINE_FREEZE',f)
 def blocked(*a,**kw):raise RuntimeError('OFFLINE_NETWORK_FORBIDDEN')
 urllib.request.urlopen=blocked
def gate(rule):
 clock(rule+'_gate_before');checkfreeze(rule);t=time.monotonic();base=G/f'gate_{rule}'
 assert not(base/'ALL_OUTPUTS_SEALED.json').exists(),'GATE_ALREADY_FINISHED'
 if not(base/'MANIFEST.json').exists():job.prepare(rule,base)
 out=job.run(rule,base,workers=2)
 if out['label']=='OUTPUTS_SEALED':out=job.collect(rule,base)
 elapsed=time.monotonic()-t;charge(rule+'_gate',elapsed,2);write(R/f'GATE_{rule}.json',dict(result=out,wall_seconds=elapsed,forecast942_hours=read(c.R/'FORECAST.json')['forecasts'][rule]['gate8_two_worker_hours']))
 clock(rule+'_gate_checkpoint',label=out['label'],wall_seconds=elapsed)
 print(json.dumps(out),flush=True)
def freeze_eye(rule):
 clock(rule+'_eye_freeze_before');t=time.monotonic();out=collector.collect_job(rule,G/f'gate_{rule}');assert out['gate_pass']and out['plant_passes']>=3 and out['null_passes']==4
 write(R/f'GATE_RECOUNT_{rule}.json',out)
 assert (ROOT/EYE_PATH).exists(),'EXPLICIT_FRAMED_PACKET_MISSING'
 z=dict(rule=rule,input_path=EYE_PATH,input_sha256=EYE_SHA,gate_base=str((G/f'gate_{rule}').relative_to(ROOT)),gate_recount_sha256=sha(R/f'GATE_RECOUNT_{rule}.json'),offline_freeze_sha256=sha(R/f'OFFLINE_FREEZE_{rule}.json'),protocol=str((c.R/f'EYE_RUN_A30_LEGAL_{rule}_R2.md').relative_to(ROOT)),protocol_sha256=sha(c.R/f'EYE_RUN_A30_LEGAL_{rule}_R2.md'),seeds=eye.SEEDS[rule],single_run=True,nulls_first=True,scientific_changes=False,files={f:sha(ROOT/f)for f in ['scripts/a30q954_common.py','scripts/a30q954_run.py']})
 write(R/f'EYE_FREEZE_{rule}.json',z)
 (R/f'EYE_RUN954_{rule}.md').write_text('# Frozen single '+rule+' A30 Eye run, step954\n\n'+json.dumps(z,indent=2)+'\n\nThe unchanged942 R2 contract binds full nominal coverage, all legal keys, no language score, four certified nulls sealed empty before the parent, independent physical re-encryption and one parent run. The packet is the explicit933 framed packet; no raw adapter. Already exposed opening/map facts are calibration. No claim of a held-out Eye prediction.\n')
 charge(rule+'_eye_freeze_recount',time.monotonic()-t)
 commit_push('Freeze earned step954 '+rule+' single A30 Eye run',[str(R.relative_to(ROOT))])
def execute_eye(rule):
 clock(rule+'_eye_before');checkfreeze(rule);fr=read(R/f'EYE_FREEZE_{rule}.json')
 for f,h in fr['files'].items():assert sha(ROOT/f)==h
 assert sha(R/f'GATE_RECOUNT_{rule}.json')==fr['gate_recount_sha256']
 assert not(G/f'eye_{rule}/PARENT_READ_STARTED.json').exists(),'ONE_SHOT_EYE_ALREADY_STARTED'
 # Hash and read only inside this earned, pushed single-run entry point.
 assert sha(ROOT/EYE_PATH)==EYE_SHA
 t=time.monotonic();out=eye.execute(rule,ROOT/EYE_PATH,G/f'gate_{rule}',G/f'eye_{rule}',2);elapsed=time.monotonic()-t
 charge(rule+'_eye',elapsed,2);write(R/f'EYE_{rule}.json',dict(result=out,wall_seconds=elapsed,forecast942_hours=read(c.R/'FORECAST.json')['forecasts'][rule]['eye_proxy_hours']))
 if out.get('complete'):
  t=time.monotonic();base=G/f'eye_{rule}';ns=eye.audit(base/'null_search');ps=eye.audit(base/'parent_search');assert len(ns)==4 and len(ps)==1
  assert [x['accepted_count']for x in ns]==out['null_counts']and ps[0]['accepted_count']==out['accepted_keys']
  write(R/f'EYE_RECOUNT_{rule}.json',dict(label='PASS',null_accepted=[x['accepted_count']for x in ns],parent_accepted=ps[0]['accepted_count'],tested_words_nulls=[x['tested_words']for x in ns],tested_words_parent=ps[0]['tested_words'],all_chunk_hashes_and_independent_domain_counts=True,null_seal_releases_parent=read(base/'parent_search/MANIFEST.json')['null_seal_sha256']==sha(base/'null_search/ALL_OUTPUTS_SEALED.json'),depths='Frozen942 histograms are partial-decoder call depths, not per-body full-key depths; no per-body claim'))
  lines=['# '+rule+' A30 Eye candidates\n'];abc=c.alphabet(30)
  for h in ps[0]['hits']:
   parent=read(base/'PARENT.json')['ciphertext'];assert physical.physical(parent,h['key'],rule,True)==h['plaintext']and physical.physical(h['plaintext'],h['key'],rule)==parent
   lines+=['Key '+json.dumps(h['key'])+'; independently re-encrypts all1027 characters.\n','```text\n'+'\n'.join(''.join(abc[a]for a in b)for b in h['plaintext'])+'\n```\n']
  if not ps[0]['hits']:lines+=['No legal key or admitted text.\n']
  (R/f'{rule}_EYE_CANDIDATES.md').write_text('\n'.join(lines));charge(rule+'_eye_recount',time.monotonic()-t)
 clock(rule+'_eye_checkpoint',label=out['label'],wall_seconds=elapsed);print(json.dumps(out),flush=True)
def forecast(rule):
 old=read(c.R/'FORECAST.json')['forecasts'];ratios_g=[223/(old['L1']['gate8_two_worker_hours']*3600)];ratios_e=[211/(old['L1']['eye_proxy_hours']*3600)]
 for r in RULES:
  if(R/f'GATE_{r}.json').exists():z=read(R/f'GATE_{r}.json');ratios_g.append(z['wall_seconds']/(old[r]['gate8_two_worker_hours']*3600))
  if(R/f'EYE_{r}.json').exists():z=read(R/f'EYE_{r}.json');ratios_e.append(z['wall_seconds']/(old[r]['eye_proxy_hours']*3600))
 g=old[rule]['gate8_two_worker_hours']*3600*max(ratios_g)*1.5;e=old[rule]['eye_proxy_hours']*3600*max(ratios_e)*1.5
 remaining=(8400-used())/2;awake=12600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();z=dict(rule=rule,gate_seconds=g,eye_seconds=e,conservative_factor=1.5,source='Largest measured actual/942 forecast ratio among L1 and completed rules',remaining_two_worker_seconds=remaining,remaining_awake_seconds=awake,reserve_seconds=1500,in_step=g+e<min(remaining,awake)-1500);write(R/f'FORECAST_{rule}.json',z);print(json.dumps(z));return z
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['pins','offline','gate','freeze_eye','eye','forecast']);p.add_argument('--rule',choices=RULES);a=p.parse_args()
 if a.mode=='pins':pins()
 else:globals()[{'eye':'execute_eye'}.get(a.mode,a.mode)](a.rule)

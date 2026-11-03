"""Finished L1 collection and queue transitions; only own lane paths mutate."""
import os,sys,json,hashlib,subprocess,shutil,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_labelprop_20261102';S=R/'STAGE_G';G=R/'generated'
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def certified_collect(base):
 from jlp948_a30load import bootstrap
 bootstrap()
 import a30_speed942_jobcollect as collector
 # Unchanged collector returns a certificate; never writes a job artifact.
 z=collector.collect_job('L1',Path(base));write(S/'L1_COLLECTOR.json',z);return z

def freeze_eye(clone,base,certificate,runtime_relative):
 from jlp948_stage_g import package
 package('results/a30_speed_20261102/PACKAGE_FREEZE_L1_R2.json','925622914b42176fd311d15763fd669396597c61cedc666a26395e8d1faf2dbd')
 assert certificate['label']=='A30_LEGAL_GATE_PASS'and certificate['gate_pass']and certificate['plant_passes']>=3 and certificate['null_passes']==4
 runtime=G/'L1_RUNTIME';runtime.mkdir(exist_ok=True)
 # Provision frozen public-book bytes and binaries solely from the FINISHED gate.
 old=Path(clone)/runtime_relative
 for name in ['engine.dylib','counter.dylib','RUNTIME_BUILD.json']:
  assert (old/name).exists(),('Finished gate runtime absent',name);shutil.copyfile(old/name,runtime/name)
 cfg=read(ROOT/'results/a30_speed_20261102/GATE_CONFIG_L1.json')
 for bid in cfg['book_hashes']:
  for name in [f'pg{bid}.txt',f'text{bid}.txt']:
   (runtime/'books').mkdir(exist_ok=True);shutil.copyfile(old/'books'/name,runtime/'books'/name)
  assert sha(runtime/'books'/f'text{bid}.txt')==cfg['book_hashes'][bid]
 inp='results/joint_labelprop_20261102/M62D/generated/EYE_INPUT.json';expected='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f';receipt=read(R/'M62D/EYE_INPUT_RECEIPT.json');assert receipt['original_framed_sha256']==expected and (ROOT/inp).stat().st_size==receipt['packet_bytes']
 files={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'scripts/jlp948_l1eye.py',ROOT/'scripts/jlp948_gdispatch.py',ROOT/'scripts/jlp948_a30load.py',ROOT/'results/a30_speed_20261102/PACKAGE_FREEZE_L1_R2.json',ROOT/'results/a30_speed_20261102/EYE_RUN_A30_LEGAL_L1_R2.md']}
 freeze=dict(label='L1_GATE_PASS',gate_base=str(Path(base).resolve()),certificate_sha256=sha(S/'L1_COLLECTOR.json'),input_path=inp,input_sha256=expected,files=files,runtime_routing_only=True,model_engine_acceptance_domain_order_nulls_unchanged=True,parent_null_seeds=[939904759,939904760,939904761,939904762],four_nulls_exhaust_and_seal_before_parent=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 for path in [R/'STAGE_G/L1_OFFLINE_FREEZE.json',R/'STAGE_G/L1_OFFLINE_PROTOCOL.json',ROOT/'scripts/jlp948_l1gate.py']:
  if path.exists():freeze['files'][str(path.relative_to(ROOT))]=sha(path)
 write(S/'L1_EYE_FREEZE.json',freeze)
 (S/'EYE_RUN_L1_948.md').write_text('# Frozen single L1 A30 Eye request,step948\n\n'+json.dumps(freeze,indent=2)+'\n\nThe unchanged942 L1 R2 contract and all51package pins apply. The path-only host keeps every new runtime/output in this step and reads the finished gate through the unchanged independent collector. It does not alter the engine,model,A30,key domain,acceptance,order,pruning,seeds,all-null-before-parent release,44-hour cap,or accepted-set retention. The explicit933 packet is carried in the clone snapshot; no raw loader. Every accepted key is independently physically decoded and re-encrypted. No automatic second Eye run. LONGJOB_WORKERS caps workers at2. Native checkpoint progress is mirrored every30seconds. Inherited942 kill/resume and engine-equivalence receipts remain binding.\n')
 request=dict(name='l1_eye948',step=948,command=[sys.executable,'-B','scripts/jlp948_l1eye.py','--gate-base',str(Path(base).resolve()),'--input',inp,'--resume'],max_hours=44,workers=2,purpose='Single frozen L1 A30 Eye run earned by certified942R2 gate;four certified zero-key parent nulls first;unchanged engine and contract')
 write(S/'REQUEST_DRAFT_L1_EYE948.json',request)
 return request

def commit_push():
 subprocess.run(['git','add','--']+[str(p.relative_to(ROOT))for p in sorted((ROOT/'scripts').glob('jlp948_*'))]+['results/joint_labelprop_20261102'],cwd=ROOT,check=True)
 subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
 subprocess.run(['git','commit','-m','Freeze earned step948 L1 A30 single Eye request'],cwd=ROOT,check=True)
 for attempt in range(6):
  z=subprocess.run(['git','push','origin','main'],cwd=ROOT)
  if z.returncode==0:return
  # All other owned work is checkpoint-committed before a queue dispatch, so no
  # stash or destructive shared-state operation is needed.
  subprocess.run(['git','pull','--rebase','origin','main'],cwd=ROOT,check=True)
 raise RuntimeError('push retry limit')

def dispatch(clone,runtime_relative='results/a30_speed_20261102/generated'):
 from jlp948_stage_g import package
 base=Path(clone)/runtime_relative/'gate_L1';assert (base/'RESULT.json').exists()
 cert=certified_collect(base);row=dict(label='L1_GATE_PASS'if cert['label']=='A30_LEGAL_GATE_PASS'else'L1_GATE_FAILS',certificate=cert)
 request=ROOT/'results/longjob/generated/REQUEST.json'
 if cert['label']=='A30_LEGAL_GATE_PASS':
  try:
   req=freeze_eye(clone,base,cert,runtime_relative);commit_push()
   if request.exists()and read(request)!=req:row.update(label='SLOT_BUSY',pending=read(request).get('name'))
   else:write(request,req);row.update(label='L1_EYE_REQUESTED',request=req)
  except Exception as exc:row.update(label='EYE_REQUEST_BLOCKED',gap=repr(exc))
 else:
  row['failed_mandatory_conditions']=dict(plant_passes=cert.get('plant_passes'),null_passes=cert.get('null_passes'),complete=cert.get('complete'),charged_awake_seconds=cert.get('charged_awake_seconds'),required='>=3/4plants;4/4zero-keynulls;completewithin44hours')
  draft=ROOT/'results/a30_speed_20261102/REQUEST_DRAFT_H3_R2.json';d=read(draft);row['H3_package']=package(d['package'],d['package_sha256'])
  if not request.exists()or request.read_bytes()==draft.read_bytes():request.parent.mkdir(parents=True,exist_ok=True);request.write_bytes(draft.read_bytes());row['next_job']='a30_speed942_h3'
  else:row['pending_request']=read(request).get('name')
 write(S/'L1_DISPATCH.json',row);print(json.dumps(row),flush=True);return row
if __name__=='__main__':dispatch(sys.argv[1])

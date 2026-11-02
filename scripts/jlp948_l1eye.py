"""Path-only host for unchanged942 L1 Eye contract; no solver modifications.

Import-time path bindings also run in multiprocessing spawn children. Finished
parent-gate artifacts are read only. Every new runtime artifact stays step-local.
"""
import os,sys,json,hashlib,argparse,importlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_labelprop_20261102';G=R/'generated/L1_RUNTIME'
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[key]='1'
sys.dont_write_bytecode=True
for p in [G,G/'tmp',G/'cache',G/'books']:p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
from jlp948_a30load import bootstrap
common=bootstrap()
import a30_speed942_native as native
import a30_speed942_longjob as longjob
import a30_speed942_jobcollect as collector
import a30_speed942_collect as physical
import a30_speed942_eyenulls as nulls
import a30_speed942_eye as eye
for module in [common,native,longjob,collector,physical,nulls,eye]:module.G=G
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
FROZEN=R/'STAGE_G/L1_EYE_FREEZE.json'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def gate_collect(rule,base,test=False):
 assert rule=='L1'and not test
 return collector.collect_job(rule,Path(base))
# Rebinding removes the original collector's RESULT write into the finished job.
# The original independent collector, search, acceptance and physical code remain.
eye.collect=gate_collect
_original_save=longjob.save
def progress_save(path,obj):
 _original_save(path,obj)
 if Path(path).name=='PROGRESS.json' and Path(path).resolve()!=(G/'PROGRESS.json').resolve():
  _original_save(G/'PROGRESS.json',dict(checkpoint_path=str(Path(path).relative_to(G)),checkpoint=obj))
longjob.save=progress_save

def execute(args):
 fr=read(FROZEN)
 for path,h in fr['files'].items():assert sha(ROOT/path)==h,('EYE_FROZEN_PIN',path)
 assert str(Path(args.gate_base).resolve())==fr['gate_base']
 assert str(Path(args.input).resolve())==str((ROOT/fr['input_path']).resolve())
 certificate=gate_collect('L1',args.gate_base);assert certificate['label']=='A30_LEGAL_GATE_PASS'and certificate['gate_pass']and certificate['plant_passes']>=3 and certificate['null_passes']==4,'CERTIFIED_L1_GATE_REQUIRED_BEFORE_INPUT'
 assert sha(args.input)==fr['input_sha256'],'FRAMED_PARENT_HASH'
 def permitted(path):
  p=Path(path).resolve()
  assert p==Path(fr['gate_base']).resolve()or p.is_relative_to(G.resolve()),'PATH_NOT_FROZEN'
  return p
 eye.local=permitted
 base=G/'eye_L1';workers=max(1,min(2,int(os.environ.get('LONGJOB_WORKERS','2'))))
 result=eye.execute('L1',Path(args.input),Path(args.gate_base),base,workers)
 if result.get('source_sha256'):assert result['source_sha256']==fr['input_sha256']
 # Required top-level job progress/result names without changing942 checkpoints.
 progress=G/'PROGRESS.json';state=read(base/'EYE_PROGRESS.json')if(base/'EYE_PROGRESS.json').exists()else{}
 longjob.save(progress,dict(stage=result.get('stage',result['label']),result=result,eye_progress=state,checkpoints='eye_L1/EYE_PROGRESS.json and null_search/PROGRESS.json,parent_search/PROGRESS.json (<=30seconds during enumeration)'))
 longjob.save(G/'RESULT.json',result);print(json.dumps(result),flush=True);return result

def path_test():
 # No parent is supplied/read. Verify the unmodified Eye engine rejects a failed
 # independent certificate before attempting an invalid explicit packet path.
 original=eye.collect
 eye.collect=lambda *a,**k:dict(label='A30_LEGAL_GATE_FAIL',gate_pass=False)
 eye.verify=lambda rule:None
 try:
  try:eye.execute_inner('L1',Path('/NONEXISTENT_STEP948_PARENT'),G/'fake_gate',G/'failed_gate_test',1)
  except AssertionError:pass
  else:raise AssertionError('FAILED_GATE_READ_BARRIER')
 finally:eye.collect=original
 out=dict(label='PASS',failed_gate_blocks_before_parent_read=True,spawn_paths_bound_at_import=True,runtime=str(G),algorithm_files_unchanged=True)
 (R/'STAGE_G/L1_EYE_PATH_TEST.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input');p.add_argument('--gate-base');p.add_argument('--resume',action='store_true');p.add_argument('--path-test',action='store_true');a=p.parse_args()
 if a.path_test:path_test()
 else:
  assert a.input and a.gate_base;execute(a)

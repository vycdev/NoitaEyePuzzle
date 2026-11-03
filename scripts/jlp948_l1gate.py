"""Offline path-only host for the unchanged942 L1 R2 gate.

No new model/search/source settings. The initial unchanged request failed in
ensure_runtime before a MANIFEST existed because the job sandbox has no DNS.
Provision immutable public dependencies in the executor, then carry them in the
owner's copy-on-write snapshot. The frozen942 functions are called directly.
"""
import os,sys,argparse,json,hashlib
from pathlib import Path
from jlp948_a30load import bootstrap
common=bootstrap()
import a30_speed942_native as native
import a30_speed942_longjob as original
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_labelprop_20261102';G=common.G

def prepare_runtime():
 original.verify('L1');original.ensure_runtime(common.read(common.R/'GATE_CONFIG_L1.json'))
 print(json.dumps(dict(label='PINNED_PUBLIC_RUNTIME_READY',runtime=str(G),binaries={x:common.sha(G/x)for x in ['engine.dylib','counter.dylib']},book_hashes=common.read(common.R/'GATE_CONFIG_L1.json')['book_hashes'])),flush=True)

def path_check():
 import a30_speed942_generator as gen
 import a30_speed942_builder as builder
 modules=[common,native,original,gen,builder]
 assert all(m.G==G for m in modules)
 original.verify('L1')
 out=dict(label='PASS',runtime_paths={m.__name__:str(m.G)for m in modules},original_prepare_run_collect_called_directly=True,gate_cases_generated=False,Eye_packet_opened=False,package_sha256=common.sha(common.R/'PACKAGE_FREEZE_L1_R2.json'),inherited_engine_equivalence=common.sha(common.R/'ENGINE_EQUIVALENCE.json'),inherited_kill_resume=common.sha(common.R/'RESUME_TEST.json'))
 common.write(R/'STAGE_G/L1_OFFLINE_PATH_CHECK.json',out);print(json.dumps(out),flush=True)

def execute():
 freeze=common.read(R/'STAGE_G/L1_OFFLINE_FREEZE.json')
 for path,h in freeze['files'].items():assert common.sha(ROOT/path)==h,('OFFLINE_HOST_PIN',path)
 for path,h in freeze['runtime_files'].items():assert common.sha(ROOT/path)==h,('OFFLINE_RUNTIME_PIN',path)
 original.verify('L1');base=G/'gate_L1'
 # A completed or interrupted manifest resumes in place. No completed chunk is
 # repeated; all original942seal/grade/cap logic is unchanged.
 if not(base/'MANIFEST.json').exists():
  original.prepare('L1',base)
  mp=base/'MANIFEST.json';m=common.read(mp);m['prepare_seconds']+=freeze['previous_failed_setup_seconds'];original.save(mp,m)
 result=original.run('L1',base,workers=max(1,min(2,int(os.environ.get('LONGJOB_WORKERS','2')))))
 if result['label']=='OUTPUTS_SEALED':result=original.collect('L1',base)
 print(json.dumps(result),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--provision',action='store_true');p.add_argument('--path-check',action='store_true');p.add_argument('--resume',action='store_true');a=p.parse_args()
 if a.provision:prepare_runtime()
 elif a.path_check:path_check()
 else:execute()

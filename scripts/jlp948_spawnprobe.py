"""Non-numerical spawned-worker path check; never opens any packet."""
import os,json,multiprocessing
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def probe(_):
 import jlp948_l1eye as host
 return dict(common=str(host.common.G),native=str(host.native.G),worker=str(host.longjob.G),eye=str(host.eye.G),nulls=str(host.nulls.G),collector=str(host.collector.G),pid=os.getpid())
if __name__=='__main__':
 with multiprocessing.get_context('spawn').Pool(1)as pool:row=pool.map(probe,[0])[0]
 expected=str(ROOT/'results/joint_labelprop_20261102/generated/L1_RUNTIME');assert all(row[k]==expected for k in ['common','native','worker','eye','nulls','collector']);out=dict(label='PASS',spawned_worker_paths=row,expected=expected,Eye_packet_opened=False,numerical_searches=0,child_joined=True)
 (ROOT/'results/joint_labelprop_20261102/STAGE_G/L1_SPAWN_PATH_TEST.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

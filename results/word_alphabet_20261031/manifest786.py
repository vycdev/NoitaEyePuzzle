print('786_MANIFEST_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,os
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v3context786 import *

def run():
 clock('delivery_manifest_before',delivery=True);bulk=D/'generated';files=[];links=[]
 for parent,dirs,names in os.walk(bulk,followlinks=False):
  dirs[:]=[n for n in dirs if n not in ['tmp','cache','__pycache__']]
  for n in names:
   p=pathlib.Path(parent)/n;relative=str(p.relative_to(D))
   if n.endswith('.cpu') or any(tag in n for tag in ['manifest','delivery','artifact','budget']):continue
   if p.is_symlink():links.append(dict(path=relative,target=os.readlink(p)));continue
   files.append(dict(path=relative,bytes=p.stat().st_size,sha256=sha(p)))
  for n in dirs:
   p=pathlib.Path(parent)/n
   if p.is_symlink():links.append(dict(path=str(p.relative_to(D)),target=os.readlink(p)))
 save('GENERATED_MANIFEST.json',dict(files=files,symlinks=links,total_regular_bytes=sum(p['bytes'] for p in files),scope='All stable owned scientific/validation bulk and retired cohorts. Own live delivery logs/heartbeats and disposable caches/tmp are excluded. No external lane bulk is copied.'))
 # Aggregate and authenticate every recorded Node dependency, without any search
 # outside this exact task's own emitted pin manifests.
 pins={};changed=[];owned_versions=collections.defaultdict(set);final_owned={}
 for p in bulk.rglob('*.pins.json'):
  for q in read(p):
   path=q['path'];h=q['sha256']
   if path.startswith(str(D)+'/'):
    owned_versions[path].add(h)
    if '/generated/v3/' in str(p):
     if path in final_owned:assert final_owned[path]==h
     final_owned[path]=h
   else:
    if path in pins and pins[path]!=h:changed.append(dict(path=path,previous=pins[path],next=h))
    pins[path]=h
 assert not changed,changed
 for p,h in pins.items():assert sha(p)==h,('historical dependency changed',p)
 for p,h in final_owned.items():assert sha(p)==h,('final owned Node source changed',p)
 save('DEPENDENCY_PRESERVATION.json',dict(passed=True,files=[dict(path=p,sha256=h) for p,h in sorted(pins.items())],different_historical_versions_in_run=changed,historical_unchanged=True,owned_source_versions={p:sorted(v) for p,v in owned_versions.items()},final_owned_sources=final_owned,owned_version_scope='Retired prototype lifecycle/repair changes are preserved. The final cohort has one unchanged owned Node-source hash, checked against the live file and final science freeze.'))
 stalls=[]
 for p in [D/'STARTUP_STALLS.jsonl',D/'generated/v2/STARTUP_STALLS.jsonl',D/'generated/v3/STARTUP_STALLS.jsonl']:
  if p.exists():stalls.extend(rows(p))
 s=state();save('FINAL_CONTROL_AUDIT.json',dict(passed=s['controls_done'] and not s['failed_control'] and s['complete'],state=s,state_hash=sha(D/'CONTROL_LEDGER.json'),repairs=read(D/'REPAIRS.json'),STARTUP_STALLS=stalls,dropped_trials=read(D/'MAIN_COUNTS.json')['no_value'],unstarted_retired_main=dict(status='NOT_RUN',packet_file_row_count=0,scope='The second retired prototype created an empty file before its intentional stop;0 is an archival row count, never a measured zero.'),retired1='RETIRED_COHORT1.json',retired2='FINAL_CIPHER_REDRAW_FREEZE.json',no_source_failure_verdict_gate=True,mean_interval_scope='MEAN_COUNT_INTERVALS.json distinguishes exact sample means/conservative finite-sample bounds from exact binomial event intervals.',clock=clock('delivery_manifest_after',delivery=True)))
if __name__=='__main__':run()

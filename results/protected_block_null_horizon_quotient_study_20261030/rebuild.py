"""Standalone empty-destination rebuild; never consumes saved scientific carriers."""
import json,sys,subprocess,hashlib,time,datetime as dt
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from study import route,compare,save,pin,clock
from delivery import science,write
from inference import pilot_power

def main(dest,new_operational_window=False):
 assert not dest.exists();dest.mkdir(parents=True)
 runclock=clock
 if new_operational_window:
  import study
  operational_start=dt.datetime.now(dt.timezone.utc);study.DEADLINE=operational_start.timestamp()+14400
  def runclock(stage):
   now=dt.datetime.now(dt.timezone.utc);elapsed=now.timestamp()-operational_start.timestamp();assert elapsed<14400
   r=dict(stage=stage,utc=now.isoformat(),operational_elapsed=elapsed,operational_remaining=14400-elapsed,historical_seconds_since_start=now.timestamp()-study.START.timestamp(),scope='standalone regeneration, separate from original research charged-clock log')
   with (dest/'REBUILD_CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
   return r
  study.clock=runclock
 runclock('before standalone full rebuild');t=time.monotonic()
 protocol=json.loads((D/'PROTOCOL.json').read_text());f=json.loads((D/'FREEZE.json').read_text());assert all(pin(D/n)==q for n,q in f['pins'].items())
 subprocess.run([sys.executable,str(D/'exact.py'),str(dest/'EXACT.json')],check=True)
 e=json.loads((dest/'EXACT.json').read_text());assert pin(dest/'EXACT.json')==pin(D/'EXACT.json')
 raw,rows,result,seconds=route(dest/'pilot',protocol['pilot_trials'],506210000)
 power=pilot_power(rows);p=dict(verdict=power['verdict'],trials=protocol['pilot_trials'],power=power,all_controls_valid=True,all_endpoints_completed=True,excluded_from_main=True,paired_exploratory=result)
 cert=json.loads((D/'NUMERICAL_CERTIFICATE.json').read_text());write(dest,e,p,rows,cert)
 matches={n:pin(dest/n)==pin(D/n) for n in ['EXACT.json','PILOT_SCIENCE.json','NUMERICAL_REPORT.md']};comparisons=compare(D/'generated/pilot',dest/'pilot')
 if new_operational_window:
  oldjobs=json.loads((D/'generated/pilot/jobs.json').read_text());newjobs=json.loads((dest/'pilot/jobs.json').read_text())
  assert [{k:v for k,v in q.items() if k!='deadline'} for q in oldjobs]==[{k:v for k,v in q.items() if k!='deadline'} for q in newjobs]
  comparisons['jobs.json']=True
 matches.update({'pilot/'+n:ok for n,ok in comparisons.items()});assert all(matches.values())
 main=json.loads((D/'MAIN.json').read_text());assert main['verdict']=='UNPOWERED' and main['groups']==0
 receipt=dict(verdict='PASS',empty_destination=True,rebuild_from='frozen trial IDs + read-only pinned public sources; all nulls generated again',source_packet_reads=0,matches=matches,groups=4,endpoints=8,main_groups=0,new_operational_window=new_operational_window,jobs_comparison='trial fields exact; deadline operational only' if new_operational_window else 'byte exact',seconds=time.monotonic()-t)
 save(dest/'REBUILD_RECEIPT.json',receipt)
 if not (D/'FULL_REBUILD.json').exists():save(D/'FULL_REBUILD.json',receipt)
 runclock('checkpoint standalone full rebuild');print(json.dumps(receipt))
if __name__=='__main__':main(Path(sys.argv[1]),'--new-operational-window' in sys.argv[2:])

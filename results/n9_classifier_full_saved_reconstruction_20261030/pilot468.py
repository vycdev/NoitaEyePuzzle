"""Frozen three-case candidate-only pilot, with independent empty-storage rebuild."""
import datetime,hashlib,json,pathlib,time,shutil
import run468 as run
R=pathlib.Path(__file__).resolve().parent;G=R/'generated';pilot=[289100001,289100007,349200000]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def configure(root):
 run.R=root;run.G=root/'generated';(run.G/'exports').mkdir(parents=True,exist_ok=True);(run.G/'pools').mkdir(parents=True,exist_ok=True)
def runset(root):
 configure(root); times={}
 for tag in pilot:
  t=time.monotonic();run.export(tag);run.process(tag);times[str(tag)]=time.monotonic()-t
 rows=[]
 for tag in pilot:
  x=json.loads((run.G/'pools'/f'{tag}.json').read_text());rows.append({'tag':tag,'seeds':x['num_seeds'],'positive_classes':x['positive_classes'],'selected':x['selected'],'prefixes':x['prefixes'],'physical_seeds':x['physical_seeds'],'physical_aggregate':x['physical_aggregate']})
 (run.G/'pilot_report.json').write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n');return times
start=time.monotonic();first=runset(R)
other=G/'pilot_empty_rebuild';shutil.rmtree(other,ignore_errors=True);other.mkdir();second=runset(other)
files=['generated/pilot_report.json']+[f'generated/{folder}/{tag}.json' for folder in ('exports','pools') for tag in pilot]
matches={f:digest(R/f)==digest(other/f) for f in files};assert all(matches.values())
now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-datetime.datetime(2026,10,30,3,47,18,tzinfo=datetime.timezone.utc)).total_seconds();forecast=2*20*max(first.values())+900
receipt={'stage':'candidate pilot','utc':now.isoformat(),'elapsed_awake_conservative_seconds':elapsed,'first_seconds':first,'rebuild_seconds':second,'identical':matches,'doubled_20_worst_case_forecast_with_900s_reserve':forecast,'remaining_seconds':10800-elapsed,'budget_ok':forecast<10800-elapsed,'wall_seconds':time.monotonic()-start}
(R/'PILOT.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if not receipt['budget_ok']:raise SystemExit('forecast exceeds remaining budget')

import pathlib,subprocess,time,datetime,hashlib,json,os,sys
D=pathlib.Path(__file__).resolve().parent; R=D.parent.parent; G=D/'generated';PY=sys.executable
start=datetime.datetime.fromisoformat(json.loads((D/'START.json').read_text())['utc'].replace('Z','+00:00')); log=[]
def tick(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-start).total_seconds();assert elapsed<9600,(stage,elapsed)
 log.append({'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed});(D/'CHECKPOINTS.json').write_text(json.dumps(log,indent=2)+'\n')
def call(args):
 t=time.monotonic();subprocess.run(args,cwd=R,check=True);return time.monotonic()-t
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def worker(stage,n,seed):return call(['node',str(D/'worker.cjs'),stage,str(n),str(seed)])
def analysis(stage,n,seed,dest):return call([PY,str(D/'run_analysis.py'),stage,str(n),str(seed),str(dest)])
tick('before pilot and forecast');call([PY,str(D/'verify_freeze.py')])
a=worker('pilot',4,355010000);b=worker('pilot_replay',4,355010000);assert (G/'pilot.jsonl').read_bytes()==(G/'pilot_replay.jsonl').read_bytes()
analysis('pilot',4,355010000,G/'pilot_analysis');call([PY,str(D/'pilot_plant.py')])
c=analysis('fixture',32,355000000,G/'timing1');d=analysis('fixture',32,355000000,G/'timing2')
for name in ['tables.json','bootstrap.json','report.md']:assert (G/'timing1'/name).read_bytes()==(G/'timing2'/name).read_bytes()
# conservative double of full generation + full validation/analysis and regeneration.
forecast=2*(16*max(a,b)+2*max(c,d));elapsed=(datetime.datetime.now(datetime.timezone.utc)-start).total_seconds();p={'pilot_generation_seconds':[a,b],'full_fixture_analysis_seconds':[c,d],'forecast_seconds':forecast,'delivery_reserve_seconds':1200,'seconds_remaining':10800-elapsed,'fits':forecast+1200<10800-elapsed};(D/'FORECAST.json').write_text(json.dumps(p,indent=2)+'\n');assert p['fits']
tick('pilot and forecast complete; before fresh cohort');worker('fresh',32,355100000)
packet=G/'fresh.jsonl';(D/'FRESH_STREAM_SEAL.json').write_text(json.dumps({'bytes':packet.stat().st_size,'sha256':hashfile(packet)},indent=2)+'\n')
tick('fresh stream sealed; before closed analysis');analysis('fresh',32,355100000,G/'fresh_analysis')
seal={str(p.relative_to(D)):{'bytes':p.stat().st_size,'sha256':hashfile(p)} for p in [packet,G/'fresh_analysis/tables.json',G/'fresh_analysis/bootstrap.json',G/'fresh_analysis/report.md']};(D/'FRESH_CLOSED_SEAL.json').write_text(json.dumps(seal,indent=2)+'\n')
tick('fresh tables and report sealed; before regeneration');worker('regenerated',32,355100000);assert packet.read_bytes()==(G/'regenerated.jsonl').read_bytes()
analysis('regenerated',32,355100000,G/'regenerated_analysis')
for name in ['tables.json','bootstrap.json','report.md']:assert (G/'fresh_analysis'/name).read_bytes()==(G/'regenerated_analysis'/name).read_bytes(),name
call([PY,str(D/'verify_freeze.py')]);tick('regeneration and scientific hash verification complete')

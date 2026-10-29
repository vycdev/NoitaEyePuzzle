"""Serial study controller. All paths are task-owned; UTC charges wall time as awake."""
import datetime,hashlib,json,os,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent.parent; GEN=HERE/'generated'; PY=sys.executable
START=datetime.datetime.fromisoformat('2026-10-29T23:18:38+00:00'); DEADLINE=START+datetime.timedelta(hours=3); RESERVE=1200
ENV=os.environ.copy();ENV.update({'NOITA_DATA_ROOT':str(ROOT),'EDIT_NAMESPACE':'336000000','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','TMPDIR':str(GEN/'tmp'),'PYTHONPYCACHEPREFIX':str(GEN/'cache')});(GEN/'tmp').mkdir(parents=True,exist_ok=True);(GEN/'cache').mkdir(parents=True,exist_ok=True)
def now():return datetime.datetime.now(datetime.timezone.utc)
def check(stage,reserve=True):
 remaining=(DEADLINE-now()).total_seconds(); print(json.dumps({'stage':stage,'utc':now().isoformat(),'seconds_left':remaining}),flush=True)
 if remaining <= (RESERVE if reserve else 0):raise RuntimeError('three-hour time cap / delivery reserve')
def run(cmd,output=None):
 with (open(output,'wb') if output else open(os.devnull,'wb')) as dest:
  subprocess.run(cmd,cwd=ROOT,env=ENV,stdout=dest,check=True,timeout=max(1,(DEADLINE-now()).total_seconds()-RESERVE))
def digest(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def manifest(directory):return {str(p.relative_to(directory)):digest(p) for p in sorted(directory.rglob('*')) if p.is_file()}
def write(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def generate(ids,out):
 out.mkdir(parents=True,exist_ok=False)
 for n,id in enumerate(sorted(ids)):
  check('packet '+str(id));run(['node',str(HERE/'study.cjs'),str(id)],out/f'{id}.jsonl')
def reduce(out,ids,results):
 idsfile=results.parent/(results.name+'_ids.json');write(idsfile,sorted(ids));run([PY,str(HERE/'reduce.py'),str(out),str(idsfile),str(results)])
def seal(files,out,extra):
 write(out,{'utc':now().isoformat(),'files':{str(p.relative_to(HERE)):digest(p) for p in files},**extra})
def controls():
 check('controls');start=time.monotonic();base=GEN/'controls';base.mkdir(parents=True,exist_ok=False)
 for d in ['a','b']:
  gen=base/d;gen.mkdir();run(['node',str(HERE/'study.cjs'),'361000000'],gen/'361000000.jsonl');run([PY,str(HERE/'reduce.py'),str(gen),str(HERE/'control_ids.json'),str(gen/'report')]);run([PY,str(HERE/'fixture_controls.py'),str(gen/'fixtures')],gen/'fixture_receipt.json');run(['node',str(HERE/'legal_controls.cjs')],gen/'legal_receipt.json');run([PY,str(HERE/'corruption_controls.py'),str(gen/'361000000.jsonl')],gen/'corruption_receipt.json')
 require_equal(manifest(base/'a'),manifest(base/'b'),'control regeneration')
 seal([HERE/p for p in ['PROTOCOL.md','SELECTORS.json','PINS.json','study.cjs','source_replay.cjs','physical_replay.cjs','reduce.py','fixture_controls.py','legal_controls.cjs','corruption_controls.py','run_study.py','control_ids.json']],HERE/'CONTROLS_SEAL.json',{'status':'PASS','elapsed_seconds':time.monotonic()-start,'generated_manifest':manifest(base/'a'),'development_failures':['fixture entrypoint typo corrected','requested-reader mutation initially matched actual value; changed mutation to different value','fixture report check initially expected net as gross loss; corrected independent arithmetic']})
def require_equal(a,b,label):
 if a!=b:raise RuntimeError(label+' mismatch')
def pilot():
 check('pilot');start=time.monotonic();ids=json.loads((HERE/'SELECTORS.json').read_text())['pilot'];base=GEN/'pilot';base.mkdir(parents=True,exist_ok=False)
 generate(ids,base/'a');reduce(base/'a',ids,base/'tables_a');generate(ids,base/'b');reduce(base/'b',ids,base/'tables_b');require_equal(manifest(base/'a'),manifest(base/'b'),'pilot packet');require_equal(manifest(base/'tables_a'),manifest(base/'tables_b'),'pilot table and report')
 elapsed=time.monotonic()-start;forecast=elapsed*8*2;remaining=(DEADLINE-now()).total_seconds()-RESERVE
 if forecast>remaining:raise RuntimeError('pilot doubled 64-group forecast exceeds remaining time with reserve')
 seal([HERE/p for p in ['PROTOCOL.md','SELECTORS.json','PINS.json','CONTROLS_SEAL.json','study.cjs','source_replay.cjs','physical_replay.cjs','reduce.py','fixture_controls.py','legal_controls.cjs','corruption_controls.py','run_study.py']],HERE/'MAIN_FREEZE.json',{'status':'PASS','pilot_ids':ids,'pilot_seconds_full_regeneration':elapsed,'twofold_main_forecast_seconds':forecast,'seconds_available_after_reserve':remaining,'pilot_packet_manifest':manifest(base/'a'),'pilot_table_manifest':manifest(base/'tables_a')})
def mainrun():
 check('main');ids=json.loads((HERE/'SELECTORS.json').read_text())['main'];base=GEN/'main';base.mkdir(parents=True,exist_ok=False)
 generate(ids,base/'a');reduce(base/'a',ids,base/'tables_a')
 seal([base/'tables_a'/'TABLES.json',base/'tables_a'/'REPORT.md'],HERE/'MEASUREMENT_SEAL.json',{'status':'PASS','packet_manifest':manifest(base/'a'),'table_manifest':manifest(base/'tables_a')})
 check('validation');generate(ids,base/'b');reduce(base/'b',ids,base/'tables_b');require_equal(manifest(base/'a'),manifest(base/'b'),'main packets');require_equal(manifest(base/'tables_a'),manifest(base/'tables_b'),'main tables/report')
 write(HERE/'VALIDATION.json',{'status':'PASS','finished_utc':now().isoformat(),'elapsed_utc_charged_awake_seconds':(now()-START).total_seconds(),'main_records_byte_exact':True,'tables_and_report_byte_exact':True,'independent_reducer_validated_all':True})
if __name__=='__main__':
 mode=sys.argv[1];{'controls':controls,'pilot':pilot,'main':mainrun}[mode]()

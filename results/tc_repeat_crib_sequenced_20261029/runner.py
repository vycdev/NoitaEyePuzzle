"""Step 163 frozen stage runner. Run with: python3 runner.py rehearsal|freeze|pilot|main|final."""
import os,sys,json,hashlib,pathlib,subprocess,time,datetime,shutil
P=pathlib.Path('results/tc_repeat_crib_sequenced_20261029'); G=P/'generated'; OLD=pathlib.Path('results/tc_repeat_crib_precision_20261029'); L=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results'); W=P/'worker121.cjs'; START=1793287103
os.environ.update({k:'1' for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS','UV_THREADPOOL_SIZE','PYTHONDONTWRITEBYTECODE']});os.environ['NOITA_DATA_ROOT']='/Users/vycdev/code/NoitaEyePuzzle';os.environ['TMPDIR']=str(G.resolve());os.environ['TMP']=os.environ['TEMP']=os.environ['TMPDIR']
def h(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def dump(p,o):pathlib.Path(p).write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
def clock(s):
 now=time.time(); assert now-START<9600, 'delivery reserve reached'
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':now-START})+'\n')
def cmd(*args):
 with (G/'commands.jsonl').open('a') as f:f.write(json.dumps(list(map(str,args)))+'\n')
 subprocess.run(list(map(str,args)),check=True,stdout=subprocess.DEVNULL)
def py(name,*args):cmd(sys.executable,P/'import_audit.py',P/name,*args)
def worker(stage,job,out):cmd('node',W,stage,job,out,START+9600)
def inputs():
 entries={}
 for proto in [L/'two_class_deck_20261029/PROTOCOL.json',L/'tc_late_onset_20261029/PROTOCOL.json']:
  for x in json.loads(proto.read_text())['pins']:entries[x['path']]=x['sha256']
 for x in json.loads((OLD/'GENERATED_MANIFEST.json').read_text())['files']:entries[x['path']]=x['sha256']
 for d in ['two_class_deck_20261029','tc_late_onset_20261029']:
  m=json.loads((L/d/'GENERATED_MANIFEST.json').read_text())
  for x in m['files']:
   if pathlib.Path(x['path']).name in ('pilot_packets.jsonl','pilot_scores.jsonl','main_packets.jsonl','main_scores.jsonl'):
    entries[x['path']]=x['sha256']
 for x in json.loads((OLD/'INPUT_AUDIT.json').read_text())['exceptions_and_protocol_hashes']:entries[x['path']]=x['expected']
 for name,x in json.loads((OLD/'PROTOCOL.json').read_text())['code_sha256'].items():entries[str(OLD/name)]=x
 bad=[p for p,v in entries.items() if not pathlib.Path(p).is_file() or h(p)!=v]
 assert not bad,('input pin failures',bad)
 return entries
def commands(stage):
 py('analyze.py',stage,'seal'); py('analyze.py',stage,'grade'); py('stats.py',stage); py('validate.py',stage)
def replay(prefix):
 jobs=json.loads((G/'main_jobs.json').read_text())[:24]; (G/'replay_jobs.json').write_text(json.dumps(jobs)+'\n'); out=G/(prefix+'_replay_packets.jsonl');out.unlink(missing_ok=True);worker('main',G/'replay_jobs.json',out)
 expected=(G/'main_packets.jsonl').read_bytes().splitlines()[:24]; actual=out.read_bytes().splitlines();assert expected==actual
 dump(P/(prefix.upper()+'_REPLAY.json'),{'paired_trials':8,'packets':len(actual),'byte_match':True,'sha256':h(out)})
def ioaudit(prefix, entries):
 reports=[]
 for f in G.glob('*.IO.json'):
  unexpected=[]
  for x in json.loads(f.read_text())['files']:
   if x in entries:
    if h(x)!=entries[x]:unexpected.append(x+' mismatch')
   elif x in {str(f.resolve()) for f in P.glob('*.cjs')}:pass
   elif not str(x).startswith(str(G.resolve())+'/'):unexpected.append(x+' unpinned')
  reports.append({'file':str(f),'unexpected':unexpected})
 assert all(not x['unexpected'] for x in reports),reports
 dump(P/(prefix.upper()+'_IO_AUDIT.json'),reports)
def power():
 s=json.loads((P/'PILOT_STATS.json').read_text()); o={}
 for a,v in s.items():
  q=v['pooled'];o[a]={'edge_packets':q['direct']['nonzero'],'direct_half_width':(q['direct']['interval'][1]-q['direct']['interval'][0])/2,'closure_half_width':(q['closure']['interval'][1]-q['closure']['interval'][0])/2};o[a]['pass']=o[a]['edge_packets']>=24 and max(o[a]['direct_half_width'],o[a]['closure_half_width'])<=.10
 dump(P/'PILOT_POWER.json',o);return all(x['pass'] for x in o.values())
def final_checks(prefix):
 s=json.loads((P/'MAIN_STATS.json').read_text()); passed=all(s[a][lang]['direct']['interval'][0]>=.90 for a in s for lang in ('pooled','en','fi')) and all(s[a]['pooled']['direct']['nonzero']>=50 for a in s);dump(P/(prefix.upper()+'_CHECKS.json'),{'soft_crib_prerequisite_met':passed,'grading_separation':'dataflow only','recovery_gate_credit':False})
def manifest():
 files={str(x):h(x) for x in sorted(list(P.glob('*.py'))+list(P.glob('*.cjs'))) };return files
def frozen():
 a=json.loads((P/'CODE_MANIFEST.json').read_text()); assert a['task_code']==manifest(); assert a['inputs']==inputs(); assert h(P/'RUNTIME_IMPORTS.json')==json.loads((P/'PROTOCOL.json').read_text())['runtime_imports_sha256']; assert all(h(k)==v for k,v in json.loads((P/'RUNTIME_IMPORTS.json').read_text()).items())
def receipts(prefix):
 files=[{'path':str(f),'bytes':f.stat().st_size,'sha256':h(f)} for f in sorted(G.iterdir()) if f.is_file()];dump(P/(prefix.upper()+'_GENERATED_MANIFEST.json'),{'files':files});ioaudit(prefix,inputs())
mode=sys.argv[1];clock('before '+mode)
if mode=='rehearsal':
 entries=inputs();py('fixtures.py');py('precheck.py');pre=json.loads((P/'PRECHECK.json').read_text());assert pre['counts']=={'0':8,'3':8} and all(x['status']=='MATCH' for x in pre['rows'])
 for stage in ('pilot','main'):
  py('jobs.py',stage);shutil.copyfile(G/(stage+'_jobs.json'),G/('planned_'+stage+'_jobs.json'))
  for suffix in ('packets.jsonl','jobs.json'):shutil.copyfile(OLD/'generated'/(stage+'_'+suffix),G/(stage+'_'+suffix))
  commands(stage)
  old=json.loads((OLD/(stage.upper()+'_ROWS.json')).read_text()); assert json.loads((P/(stage.upper()+'_ROWS.json')).read_text())==old
 py('paired_summary.py'); replay('rehearsal'); power();receipts('rehearsal');final_checks('rehearsal')
 dump(P/'REHEARSAL_PASS.json',{'saved_packets':'authenticated 147 pilot and main','rows_match_147':True,'precheck_16':'PASS','fixtures_and_capability':'PASS','analysis_validation_replay_receipts':'PASS','note':'147 detector reused; graph union-find independently checked by BFS'})
 for f in list(P.glob('PILOT_*.json'))+list(P.glob('MAIN_*.json'))+[P/'PAIRED_COMPARISONS.json']:
  shutil.copyfile(f,G/('rehearsal_'+f.name));f.unlink()
 for f in list(G.glob('pilot_*'))+list(G.glob('main_*'))+list(G.glob('replay_*')):f.unlink()
elif mode=='freeze':
 assert (P/'REHEARSAL_PASS.json').exists(); entries=inputs(); imports={}
 for line in (G/'rehearsal_imports.jsonl').read_text().splitlines():imports.update(json.loads(line))
 imports[str(pathlib.Path(sys.executable).resolve())]=h(pathlib.Path(sys.executable).resolve()); imports[str(pathlib.Path(shutil.which('node')).resolve())]=h(pathlib.Path(shutil.which('node')).resolve());dump(P/'RUNTIME_IMPORTS.json',imports); dump(P/'CODE_MANIFEST.json',{'task_code':manifest(),'inputs':entries,'command_inventory':['python3 runner.py rehearsal|freeze|pilot|main|final','fixtures.py','precheck.py','jobs.py STAGE','node pinned worker STAGE JOB OUTPUT DEADLINE','analyze.py STAGE seal','analyze.py STAGE grade','stats.py STAGE','validate.py STAGE','paired_summary.py','runner replay, io audit, power, manifest and final checks'], 'runtime':'Python standard library and node builtins; observed source reads checked against pins; no source clone caches'})
 proto={'start_utc':'2026-10-29T15:18:23Z','hard_cap_seconds':10800,'research_deadline_seconds':9600,'namespace':163000000,'pilot_trials':'163020000 selection','main_trials':'163100000 selection','bootstrap_seeds':'163500000..163504999','arms':['TC m16 L3 A','uniform m16 level0 A','TC m16 L3 TB3'],'c':0.015673386,'n_pilot':32,'n_main':128,'allocation':'half EN/FI, all nine books, paired trial/source where defined','gate':'each arm pilot >=24 packets with edges and direct and closure projected n128 95% half-width <=0.10','prerequisite':'pooled and both language direct 95% lower >=0.90 for every arm and >=50 nonzero packets per arm','detector':'step147 spec_detector, passage-only; earlier body prefix cuts, maximal bijections length >=24 strength >=3 literal equalities <=25%; all aligned positions; unordered pairs deduplicated; no opening edges','separation':'ciphertext graph sealed before truth grading, packets contain truth; not permissions isolated','validation':'BFS all graphs, first eight per arm independent detector and physical scatter, eight paired seed replays','limits':'finite prior, trial-cluster stratified percentile bootstrap, sparse components','code_manifest_sha256':h(P/'CODE_MANIFEST.json'),'runtime_imports_sha256':h(P/'RUNTIME_IMPORTS.json')}
 dump(P/'PROTOCOL.json',proto);(P/'PROTOCOL.sha256').write_text(h(P/'PROTOCOL.json')+'  PROTOCOL.json\n');dump(P/'PRECHECK_PASS.json',{'rehearsal_sha256':h(P/'REHEARSAL_PASS.json'),'precheck_sha256':h(P/'PRECHECK.json'),'protocol_sha256':h(P/'PROTOCOL.json'),'status':'PASS'})
elif mode in ('pilot','main'):
 frozen();assert h(P/'PROTOCOL.json')==(P/'PROTOCOL.sha256').read_text().split()[0]
 if mode=='main':assert power(), 'pilot too weak'
 py('jobs.py',mode);worker(mode,G/(mode+'_jobs.json'),G/(mode+'_packets.jsonl'));commands(mode);ioaudit(mode,inputs())
 if mode=='pilot':
  passed=power();dump(P/'FORECAST.json',{'pilot_elapsed_seconds':time.time()-START,'forecast':'main expected less than ten minutes based on 147, plus delivery reserve','pilot_pass':passed});assert passed,'STOP TOO WEAK'
 else:py('paired_summary.py');replay('main')
elif mode=='final':
 frozen();receipts('final');final_checks('final')
else:raise ValueError(mode)
clock('after '+mode)

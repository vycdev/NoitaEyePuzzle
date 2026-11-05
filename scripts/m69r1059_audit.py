"""Step1059 frozen Noita seeded-deck pin and replay receipts; one worker."""
import os,sys,json,hashlib,datetime,time,subprocess,difflib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/m69run_1059_20261105';G=R/'generated';OLD=ROOT/'results/m69c_989_20261103'
START=datetime.datetime.fromisoformat('2026-11-05T07:29:45+00:00')
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[n]='1'
for n in ['TMPDIR','TMP','TEMP']:os.environ[n]=str(G/'tmp')
os.environ.update(XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True

def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<12600
 row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
 with (R/'CLOCK1059.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(json.dumps(row),flush=True);return row

def pins():
 clock('stage0_before');d=read(OLD/'REQUEST_DRAFT_989.json');q=next(x for x in d['rows']if x['id']=='M69-01');fr=read(OLD/'FREEZE989.json');checks=[]
 def check(p,h):
  actual=sha(ROOT/p);assert actual==h,(p,actual,h);checks.append(dict(path=p,sha256=actual,bytes=(ROOT/p).stat().st_size))
 draftcommit=subprocess.check_output(['git','log','-1','--format=%H','--',str(OLD/'REQUEST_DRAFT_989.json')],text=True).strip()
 assert subprocess.check_output(['git','show',draftcommit+':results/m69c_989_20261103/REQUEST_DRAFT_989.json'])==(OLD/'REQUEST_DRAFT_989.json').read_bytes()
 assert subprocess.check_output(['git','show','362d58ee7:results/m69c_989_20261103/FREEZE989.json'])==(OLD/'FREEZE989.json').read_bytes()
 assert q['q']==8 and q['W']==16777216 and q['remaining_range']==[1,2147483647] and q['eye_null_seeds']==list(range(989900032,989900036)) and q['gate_exact']==4
 assert q['frozen_code_hashes']==fr['code_hashes']
 for p,h in q['frozen_code_hashes'].items():
  check(p,h);assert subprocess.check_output(['git','show','1372c00e0:'+p])==(ROOT/p).read_bytes()
 for p,h in read(OLD/'PINS989.json')['pins'].items():check(p,h)
 for x in d['required_ignored_inputs']:check(x['path'],x['sha256']);assert (ROOT/x['path']).stat().st_size==x['bytes']
 check('results/m69c_989_20261103/GATE_RESULTS989.json',d['gate_results_sha256']);check('results/m69c_989_20261103/GENERATED_MANIFEST989.json',d['generated_manifest_sha256'])
 gate=next(x for x in read(OLD/'GATE_RESULTS989.json')['rows']if x['q']==8);assert gate['label']=='GATED'and gate['exact_unique']==4 and gate['nulls_empty']
 original=(ROOT/'scripts/m69c_989_longrun.py').read_text();copy=original.replace('outdir.is_relative_to(G.resolve())',"outdir.is_relative_to((ROOT/'results/m69run_1059_20261105/generated').resolve())")
 assert copy!=original
 (ROOT/'scripts/m69r1059_longrun.py').write_text(copy)
 patch=''.join(difflib.unified_diff(original.splitlines(True),copy.splitlines(True),fromfile='frozen989',tofile='owned1059'))
 (R/'LONGRUN_STORAGE_DIFF1059.patch').write_text(patch)
 write(R/'PINS1059.json',dict(status='PASS',start_utc=START.isoformat(),draft_commit=draftcommit,draft_sha256=sha(OLD/'REQUEST_DRAFT_989.json'),freeze_commit=d['freeze_commit'],implementation_commit=d['implementation_commit'],row=q,checks=checks,rebuilt_binaries=[],only_copy_change='Output containment guard accepts only owned task generated directory; frozen numerical code and command arguments unchanged.',storage_diff_sha256=sha(R/'LONGRUN_STORAGE_DIFF1059.patch'),owned_runner_sha256=sha(ROOT/'scripts/m69r1059_longrun.py'),eye_access='Hash only at preflight; content first read by frozen longrun after replay controls.'))
 clock('stage0_checkpoint',status='PASS',checks=len(checks))

def replay():
 clock('stage1_before');from m69c_989_engine import Engine
 import m69c_989_reference as V
 e=Engine();a=read(OLD/'generated/answers/gate_08_0.json');lo=max(1,a['seed']-2048);hi=lo+4096;rows=[]
 for name in ['gate_08_0','gate_08_0_null0']:
  inp=read(OLD/'generated/inputs'/f'{name}.json');historic=read(OLD/'generated/outputs'/f'{name}.json');zs=[]
  for k in range(2):
   z=e.sweep(0,inp['ciphertext'],lo,hi,40);write(G/f'replay_{name}_{k}.json',z);zs.append(z)
  canonical=[{k:v for k,v in z.items()if k!='seconds'}for z in zs];assert canonical[0]==canonical[1] and zs[0]['complete']
  expected=[s for s in historic['hits']if lo<=s<hi];assert zs[0]['hits']==expected
  if name=='gate_08_0':
   assert expected==[a['seed']];pt=V.codec(0,a['effective_seed'],inp['ciphertext'],True);assert pt==a['source']['plaintext']and V.codec(0,a['effective_seed'],pt)==inp['ciphertext'];assert e.tables(0,a['seed'])==V.tables(0,a['effective_seed'])
  else:assert not expected
  rows.append(dict(name=name,range=[lo,hi],hits=expected,canonical_sha256=digest(canonical[0]),canonical_equal=True,historical_hits_equal=True,raw_sha256=[sha(G/f'replay_{name}_{k}.json')for k in range(2)],reencrypts_nine_bodies=name=='gate_08_0'))
 # Deliberately omit the planted seed; the exact recovery requirement must fail.
 z=e.sweep(0,read(OLD/'generated/inputs/gate_08_0.json')['ciphertext'],a['seed']+1,a['seed']+4097,40);caught=z['hits']!=[a['seed']];assert caught
 write(G/'replay_wrong_window.json',z)
 write(R/'REPLAY1059.json',dict(status='PASS',rows=rows,plant_exact_characters=1027,bodies_reencrypted=9,fault=dict(kind='wrong seed window excludes planted key',caught=caught,range=[a['seed']+1,a['seed']+4097]),canonical_rule='Only top-level measured seconds removed from each native call. Every other field, unknown field, counter, histogram and hit retained; sorted compact JSON UTF8. Two replays at identical short windows, historical hit-set comparison, independent physical codec and full table check. No fresh gate credit.',removed_timings=[[read(G/f'replay_{n}_{k}.json')['seconds']for k in range(2)]for n in ['gate_08_0','gate_08_0_null0']]))
 clock('stage1_checkpoint',status='PASS',canonical_pairs=2,exact_characters=1027)
if __name__=='__main__':{'pins':pins,'replay':replay}[sys.argv[1]]()

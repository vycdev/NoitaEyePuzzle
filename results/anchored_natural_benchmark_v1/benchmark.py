"""Fixed public natural-plant comparison; never access Eye or private fixtures."""
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
BASE=ROOT/'results/variable_unit_lazy_domains_v1/attempt_02/solver.py'
NEW=ROOT/'results/anchored_placement_v1/solver.py'
HELPER=ROOT/'scripts/homophonic_source_screen.py'
DATA={
 'EN':{'path':'data/reference_texts/kalevala_english_pg5186.txt','sha256':'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','length':643025,'start':417966,'alphabet':'ABCDEFGHIJKLMNOPQRSTUVWXYZ'},
 'FI':{'path':'data/reference_texts/kalevala_finnish_pg7000.txt','sha256':'23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','length':452976,'start':294434,'alphabet':'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'}}
MENU=[('window','EN','new'),('window','FI','new'),('whole','EN','new'),('whole','FI','new')]

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,value):
 with p.open('x',encoding='utf-8',newline='\n') as f: json.dump(value,f,indent=2);f.write('\n')
def now():return datetime.now(timezone.utc).isoformat()
def fixture(lang):return ROOT/f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json'
def load(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def prepare():
 receipt=read(OUT/'ADMISSION.json')
 if receipt['status']!='PASS':raise ValueError('Independent source/control admission missing')
 paths=[Path(__file__),BASE,NEW,NEW.parent/'gate.py',HELPER,fixture('EN'),fixture('FI'),OUT/'ADMISSION.json']
 pins={p.relative_to(ROOT).as_posix():sha(p) for p in paths}
 save(OUT/'STARTED.json',{'utc':now(),'hypothesis':'Anchored prefix and suffix placement checks at each expansion improve complete source recovery under identical branch order/node cap. Public plants are reused benchmarks, not blind validation.',
  'pins':pins,'corpora':DATA,'menu':MENU,'width':3,'node_cap':200000,'wall_seconds_per_case':60,
  'policy':'Window controls must both recover exact used key, eight texts and offsets before whole-source cases. Retain all cases including timeout/cap/failure; no parameter changes. The two whole-source cases run sequentially; saved previous baseline records provide node-count comparisons without a new baseline run. No actual Eye data.'})
 print('STARTED: four fixed cases')

def check_pins():
 m=read(OUT/'STARTED.json')
 for rel,expected in m['pins'].items():
  if sha(ROOT/rel)!=expected:raise ValueError('Pinned source or public fixture changed: '+rel)
 return m

def worker(stage,lang,variant):
 m=check_pins();case=OUT/f'{stage}_{lang}_{variant}'
 if not (case/'EXECUTION.json').exists():raise ValueError('No execution marker')
 entry=DATA[lang];blob=(ROOT/entry['path']).read_bytes()
 if hashlib.sha256(blob).hexdigest()!=entry['sha256']:raise ValueError('Source digest')
 pg=load('fullbody_benchmark_pg',HELPER)
 text=unicodedata.normalize('NFC',unicodedata.normalize('NFC',pg.pg_body(blob.decode('utf-8'))).upper())
 text=''.join(c for c in text if c in entry['alphabet'])
 if len(text)!=entry['length']:raise ValueError('Normalization length')
 source=text[entry['start']:entry['start']+8000] if stage=='window' else text
 data=read(fixture(lang));plant=data['plant'];bodies=plant['bodies']
 selected=NEW if variant=='new' else BASE
 sys.path.insert(0,str(selected.parent))
 solver=load('fullbody_benchmark_solver',selected)
 print(json.dumps({'stage':'solver_start','variant':variant,'language':lang,'source_length':len(source),'events':sum(map(len,bodies))}),flush=True)
 begin=time.perf_counter();result=solver.solve(bodies,[source]*len(bodies),max_unit_length=3,node_cap=200000);elapsed=time.perf_counter()-begin
 used=sorted({c for b in bodies for c in b});checks={}
 if result['status']=='MATCHED_FINITE_SOURCE':
  key=result['key'];decoded=[''.join(key[c] for c in b) for b in bodies]
  spans=[list(result['placements'][i]) for i in range(len(bodies))]
  offset=entry['start'] if stage=='whole' else 0
  expected=[[a+offset,b+offset] for a,b in zip(plant['starts'],plant['ends'])]
  checks={'used_key_exact':all(key.get(c)==data['dictionary'][c] for c in used),
   'plaintexts_exact':decoded==plant['plaintexts'],'spans_exact':spans==expected,
   'literal_spans':all(source[a:b]==plain for (a,b),plain in zip(spans,decoded))}
 else:decoded=None;spans=None
 save(case/'RESULT.json',{'status':result['status'],'variant':variant,'language':lang,'stage':stage,
  'elapsed_seconds':elapsed,'checks':checks,'used_labels':used,'decoded':decoded,'spans':spans,
  'source_sha256':entry['sha256'],'source_characters':len(source),'solver':result})
 print(json.dumps({'status':result['status'],'nodes':result['nodes'],'elapsed_seconds':elapsed,'checks':checks}),flush=True)

def run(stage,lang,variant):
 if (stage,lang,variant) not in MENU:raise ValueError('Outside fixed menu')
 check_pins()
 if stage=='whole':
  for language in DATA:
   r=read(OUT/f'window_{language}_new/RESULT.json')
   if r['status']!='MATCHED_FINITE_SOURCE' or not r['checks'] or not all(r['checks'].values()):raise ValueError('Window gate failed')
 case=OUT/f'{stage}_{lang}_{variant}';case.mkdir(exist_ok=False)
 save(case/'EXECUTION.json',{'utc':now(),'settings':[stage,lang,variant],'manifest_sha256':sha(OUT/'STARTED.json')})
 try:
  child=subprocess.run([sys.executable,str(Path(__file__).resolve()),'worker',stage,lang,variant],cwd=ROOT,capture_output=True,text=True,timeout=60)
  output=child.stdout+child.stderr
  state={'status':'PROCESS_COMPLETE' if child.returncode==0 else 'PROCESS_ERROR','returncode':child.returncode}
 except subprocess.TimeoutExpired as e:
  output=(e.stdout or b'')+(e.stderr or b'')
  if isinstance(output,bytes):output=output.decode('utf-8',errors='replace')
  state={'status':'UNKNOWN_TIMEOUT','seconds':60}
 with (case/'PROCESS.log').open('x',encoding='utf-8') as f:f.write(output)
 save(case/'PROCESS_STATUS.json',state)
 if state['status']=='PROCESS_COMPLETE':
  r=read(case/'RESULT.json');print(json.dumps({'case':case.name,'status':r['status'],'nodes':r['solver']['nodes'],'checks':r['checks'],'elapsed_seconds':r['elapsed_seconds']}))
 else:print(json.dumps({'case':case.name,**state,'last_output':output[-1000:]}))

if __name__=='__main__':
 if sys.flags.optimize:raise ValueError('Optimized Python forbidden')
 if sys.argv[1]=='prepare':prepare()
 elif sys.argv[1]=='run':run(*sys.argv[2:])
 elif sys.argv[1]=='worker':worker(*sys.argv[2:])

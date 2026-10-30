import pathlib,shutil,json,hashlib,subprocess,datetime,re
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];S=ROOT/'results/repeat_map_delay_tension_20261030'
files=[p for p in (S/'reused611').rglob('*') if p.is_file() and '__pycache__' not in str(p)]
files += [S/x for x in ('worker661.cjs','reducers644.py','detector661.cjs','TARGET_RECOUNT.json')]
pins=[]
for p in files:
 b=p.read_bytes(); rel=str(p.relative_to(ROOT)); old=subprocess.run(['git','show','HEAD:'+rel],capture_output=True,check=True).stdout
 assert old==b,rel
 pins.append(dict(path=rel,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
shutil.copytree(S/'reused611',D/'reused611',ignore=shutil.ignore_patterns('__pycache__'),dirs_exist_ok=True)
shutil.copy2(S/'reducers644.py',D/'reducers644.py');shutil.copy2(S/'detector661.cjs',D/'detector661.cjs')
s=(S/'worker661.cjs').read_text().replace('outside661','outside710').replace('[661000000,','[710000000,')
(D/'reference710.cjs').write_text(s)
# Corpora only; no inherited generated trial data.
source=S/'generated/public'
assert source.is_dir(),source
shutil.copytree(source,D/'generated/public',dirs_exist_ok=True)
public=[]
for p in sorted((D/'generated/public').rglob('*')):
 if p.is_file():public.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(D/'AUTHENTICATION.json').write_text(json.dumps(dict(status='PASS',commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=pins,public=public,changes='Own namespace710000000 and path/clock only; 632 source, K0, null, 661 detector and E/corner scalars preserved; no raw Eye input.'),indent=2,sort_keys=True)+'\n')
print('Authenticated',len(pins),'inherited files;',len(public),'public corpus files')

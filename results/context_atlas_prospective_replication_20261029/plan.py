"""Freeze both selections and all executable pins after the development gate."""
import datetime,hashlib,json
from pathlib import Path
P=Path(__file__).parent
assert json.loads((P/'PREFLIGHT.json').read_text())['status']=='PASS'
def choose(start,quota):
 counts={'en':0,'fi':0};out=[];t=start
 while min(counts.values())<quota:
  lang='en' if t%9<3 else 'fi'
  if counts[lang]<quota:out.append(t);counts[lang]+=1
  t+=1
 return out
pilot=choose(258700000,4);main=choose(258100000,16);assert not set(pilot)&set(main) and len(main)==32 and len({t%9 for t in main})==9
verification=[t for t in main if t%9<3][:4]+[t for t in main if t%9>=3][:4]
selection={'pilot':pilot,'main':main,'verification':verification,'rule':'ascending scan by trial mod 9; first 3 residues EN, remaining FI; accept until quota per language','jobs':{label:[{'id':'TB3','trial':t,'m':16,'level':3,'c':.015673386,'stage':'step258_'+label} for t in ids] for label,ids in [('pilot',pilot),('main',main)]},'namespace':258000000,'pilot_stream':258700000,'main_start':258100000,'closure_cap_seconds':10,'central_interval':'one-based ceil(.025n), ceil(.975n); ordinary midpoint median','success_rule':'descriptive only; correctness and runtime only gate pilot to main'}
(P/'SELECTOR.json').write_text(json.dumps(selection,indent=2)+'\n')
files=sorted([x for x in P.iterdir() if x.suffix in ('.py','.cjs')]+[P/'MODEL.md',P/'SELECTOR.json',P/'PREFLIGHT.json',P/'AUTH_FINAL.json',P/'FIXTURES.json',P/'CODEC_CHECK.json',P/'PHYSICAL_FIXTURES.json'])
records=[{'path':f.name,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in files]
pinpath=Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon16_20261029/MODULE_PINS.json'); pins=json.loads(pinpath.read_text())['pins']; needed=('/scripts/marathon8b_card_20261029.py','/scripts/marathon8b_detector_20261029.cjs'); external=[x for x in pins if x['path'].endswith(needed)];assert len(external)==2
for x in external:
 raw=Path(x['path']).read_bytes();assert len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256']
(P/'FREEZE.json').write_text(json.dumps({'external':external,'module_pins_sha256':hashlib.sha256(pinpath.read_bytes()).hexdigest(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'gate':'PASS','files':records,'selection':'SELECTOR.json','informed_reuse':True,'precedes_fresh_draws':True},indent=2)+'\n')
print('frozen',len(files),'files; pilot',pilot,'main',main,'verify',verification)

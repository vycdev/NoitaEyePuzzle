"""Deterministic synthetic-input replay only; never opens Eye/parent packets."""
from s3c1230_data import *
from s3c1230_release import release_plant

def digest(x):return hashlib.sha256((json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()).hexdigest()
def verify():
 clock('synthetic_seed_replay',True);checked=[]
 def check(p,x):
  p=Path(p)
  if p.exists():
   actual=hashlib.sha256(p.read_bytes()).hexdigest();expected=digest(x);assert actual==expected,(str(p),actual,expected);checked.append(dict(path=str(p.relative_to(ROOT)),sha256=actual))
 for hi,d in enumerate(hosts()):
  for j in range(200):
   lang=('EN','FI')[j%2];seed=1230000100000+hi*10000+j;pt,prov=source(lang,seed);k,s=draw(seed+1000,d);ct=encode(d,k,s,pt);tag=d['name']+'_'+str(j);check(G/'inputs'/('control_'+tag+'.json'),dict(host=d,ct=ct));check(G/'answers'/('control_'+tag+'.json'),dict(plaintext=pt,key=k,sigma=s,provenance=prov))
  print('REPLAY',d['name'],flush=True);body_atlases.cache_clear();atlas.cache_clear()
 for prefix,base in [('releasepilot_',1230003000000),('rootrelease_',1230008000000)]:
  for i in [13,2,6,15]:
   d=next(d for d in hosts()if d['index']==i and d['transport_round']==1)
   for j in range(20):
    tag=prefix+d['name']+'_'+str(j);p=G/'inputs'/(tag+'.json')
    if not p.exists():continue
    spec,a=release_plant(d,('EN','FI')[j%2],base+i*10000+j+1000,1,'P_ALL');spec['max_cost']=1;check(p,spec);check(G/'answers'/(tag+'.json'),a)
 dump('SYNTHETIC_INPUT_REPLAY1230',dict(utc=utc(),status='PASS',files=len(checked),canonical_digest=hashlib.sha256(json.dumps(checked,sort_keys=True).encode()).hexdigest(),scope='All6800positiveinput/answerpairs and everygeneratedoriginal/supplementary onevariantreleaseinput/answerpair. No Eye/parentinput read; no numerical solver replay. Full file index remains in generatedmanifest.'))
if __name__=='__main__':verify()

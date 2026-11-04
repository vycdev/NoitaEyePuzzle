import sys;sys.dont_write_bytecode=True
from jb1008_common import *
OLD=ROOT/'results/tolerant_bound_1006_20261104'
def main():
 clock('stage0_before')
 pins=[]
 for x in read(OLD/'PINS1006.json')['pins']:
  p=Path(x['path']);p=p if p.is_absolute()else ROOT/p
  assert sha(p)==x['sha256'],str(p)
  pins.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
 for p in [ROOT/'scripts/tc1006_engine.cpp',OLD/'generated/engine',ROOT/'scripts/tc1006_search.py']:
  pins.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
 calls=[json.loads(x)for x in(OLD/'generated/calls1006.jsonl').read_text().splitlines()]
 caps=[]
 for s in calls:
  if not s['name'].startswith(('PILOT_','LAD_','GATE_'))or s['exhaustive']:continue
  rows=[json.loads(x)for x in(OLD/'generated/outputs'/(s['name']+'.jsonl')).read_text().splitlines()]
  k=next(x for x in reversed(rows)if x.get('keyword_stats'))
  # At least 1000 masks and under 1000 naming nodes is a mask wall;
  # mixed high-mask/high-naming calls are naming walls under this frozen rule.
  kind='MASK'if k['masks']>=1000 and k['nodes']<1000 else 'NAMING'
  ip=OLD/'generated/inputs'/(s['name']+'.in')
  caps.append(dict(name=s['name'],A=s['A'],e=s['e'],kind=kind,last=k,hits=s['hits'],input=str(ip),input_sha256=sha(ip)))
 write(R/'CAPSET1008.json',dict(frozen_before_engine_development=True,rule='MASK iff last-keyword masks>=1000 and naming nodes<1000; all others NAMING (mixed cases identified by counters)',calls=caps,counts=dict(collections.Counter(x['kind']for x in caps))))
 write(R/'PINS1008.json',dict(pins=pins,eye_values_read=False,menus=read(OLD/'PINS1006.json')['menus']))
 replays=[]
 for name in ['PILOT_e1_p0','LAD_A27_L188_e1_w3']:
  ip=OLD/'generated/inputs'/(name+'.in');op=G/'outputs'/('S0_'+name+'.jsonl');oldop=OLD/'generated/outputs'/(name+'.jsonl')
  with ip.open()as fi,op.open('w')as fo:subprocess.run([str(OLD/'generated/engine'),str(OLD/'generated/tables/27_M61_A4.actions')],stdin=fi,stdout=fo,check=True,timeout=80)
  old=[json.loads(x)for x in oldop.read_text().splitlines()];new=[json.loads(x)for x in op.read_text().splitlines()]
  if name=='PILOT_e1_p0':
   assert [x for x in old if 'q'in x]==[x for x in new if 'q'in x]
   assert {k:v for k,v in old[-1].items()if k!='seconds'}=={k:v for k,v in new[-1].items()if k!='seconds'}
  else:assert new[-1]['status']=='UNKNOWN'and new[-1]['last_keyword']==old[-1]['last_keyword']and new[-1]['hits']==0
  replays.append(dict(name=name,input=str(ip),output=str(op),input_sha256=sha(ip),output_sha256=sha(op),summary=new[-1],exact_nonclock_match=name=='PILOT_e1_p0'))
 write(R/'REPLAYS1008.json',replays);clock('stage0_checkpoint',caps=len(caps),counts=dict(collections.Counter(x['kind']for x in caps)))
if __name__=='__main__':main()

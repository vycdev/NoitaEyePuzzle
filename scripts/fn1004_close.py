"""Separate recount and compact bulk manifest; no search or Eye source access."""
from fn1004_common import *
from fn1004_physical import encrypt,decode

def parse(p):
 it=iter(p.read_text().split());N,A,B,base=[int(next(it))for _ in range(4)];cap=float(next(it));limit,mode,fault,skip=[int(next(it))for _ in range(4)];domains=[[int(next(it))for _ in range(int(next(it)))]for _ in range(4)];q=[int(next(it))for _ in range(83)];ct=[];crib=[]
 for _ in range(B):
  n,c=int(next(it)),int(next(it));ct.append([int(next(it))for _ in range(n)]);crib.append([int(next(it))for _ in range(c)])
 assert list(it)==[];return A,ct,crib,domains

def main():
 clock('stage5_recount_before');calls=[json.loads(s)for s in (G/'calls1004.jsonl').read_text().splitlines()];assert len({s['name']for s in calls})==len(calls);nw=chars=caps=0;classes=collections.defaultdict(lambda:dict(calls=0,keys=0,caps=0,seconds=0,nodes=0))
 for s in calls:
  ip=G/'inputs'/(s['name']+'.in');op=G/'outputs'/(s['name']+'.jsonl');assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];data=[json.loads(t)for t in op.read_text().splitlines()];stat=data[-1];hh=data[:-1];A,ct,crib,domains=parse(ip);assert stat['hits']==s['hits']==len(hh)and stat['exhaustive']==s['exhaustive'];caps+=not stat['exhaustive']
  if stat['exhaustive']:assert stat['words']==math.prod(map(len,domains))
  for h in hh:
   assert sorted(h['q'])==list(range(83))and all(v in d for v,d in zip(h['w'],domains));assert all(t[:len(c)]==c for t,c in zip(h['text'],crib));assert decode(s['model'],h['w'],h['q'],ct,A)==h['text'];assert encrypt(s['model'],h['w'],h['q'],h['text'],A)==ct;nw+=1;chars+=sum(map(len,h['text']))
  k='EYE_NULL'if s['name'].startswith('EYE_NULL')else'GATE_NULL'if s['name'].startswith('GATE_NULL')else s['name'].split('_')[0];v=classes[k];v['calls']+=1;v['keys']+=len(hh);v['caps']+=not stat['exhaustive'];v['seconds']+=s['wall_seconds'];v['nodes']+=s['nodes']
 logical=[json.loads(s)for s in (G/'logical_calls.jsonl').read_text().splitlines()]if(G/'logical_calls.jsonl').exists()else[];assert len({s['name']for s in logical})==len(logical);byname={s['name']:s for s in calls}
 for s in logical:
  rr=[byname[n]for n in s['rungs']];assert len(rr)in[1,2]and rr[0]['cap_seconds']==60
  if len(rr)==2:assert not rr[0]['exhaustive']and rr[0]['status']=='UNKNOWN'and rr[1]['cap_seconds']==600
  assert s['exhaustive']==rr[-1]['exhaustive'];assert s['cap']==(not rr[-1]['exhaustive']);assert s['hits']==len({digest([h['w'],h['q']])for r in rr for h in [json.loads(t)for t in (G/'outputs'/(r['name']+'.jsonl')).read_text().splitlines()][:-1]})
 # Bind every logical call back to its exact frozen parent and entry.
 menu_cache={};parent_cache={}
 for s in logical:
  phase,arm,i=s['phase'],s['arm'],s['plant']
  if phase in ['POWER','GATE','GATE_NULL']:
   base='GATE'if phase=='GATE_NULL'else phase;mp=G/f'{base}_menu_{arm}_{i}.json';ip=G/'inputs'/f'{phase}_{arm}_{i}.json'
  elif phase=='EYE_NULL':mp=G/f'EYE_NULL_menu_{arm}_{i}.json';ip=G/'inputs'/f'EYE_NULL_{arm}_{i}.json'
  else:mp=G/f'menu_{arm}.json';ip=G/'EYE_INPUT.json'
  if str(mp)not in menu_cache:menu_cache[str(mp)]=read(mp)
  if str(ip)not in parent_cache:parent_cache[str(ip)]=read(ip)
  m=menu_cache[str(mp)];parent=parent_cache[str(ip)];e=m[s['kind']][s['index']];assert e['id']==s['entry'];expected=parent.get('ct',parent.get('ciphertext'))
  for n in s['rungs']:
   A,ct,crib,dom=parse(G/'inputs'/(n+'.in'));assert ct==expected and crib==[[ALPH[A].index(c)for c in b]for b in e['prefixes']]
 # All pre-solve input/answer/menu/null seals and null certificates.
 from fn1004_nulls import certificate
 for p in list(R.glob('POWER_INPUT_*_1004.json'))+([R/'GATE_INPUT_SEAL1004.json']if(R/'GATE_INPUT_SEAL1004.json').exists()else[]):
  phase='GATE'if p.name.startswith('GATE')else'POWER'
  for x in read(p)['plants']:
   arm,i=x['arm'],x['plant'];assert sha(G/'inputs'/f'{phase}_{arm}_{i}.json')==x['input_sha256'];assert sha(G/'answers'/f'{phase}_{arm}_{i}.json')==x['answer_sha256'];assert sha(G/f'{phase}_menu_{arm}_{i}.json')==x['menu_sha256']
   if phase=='GATE':assert sha(G/'inputs'/f'GATE_NULL_{arm}_{i}.json')==x['null_sha256']
 for p in (G/'inputs').glob('*NULL_*.json'):
  x=read(p);c=x['certificate'];arm_i=p.stem.split('_NULL_',1)[1];parent=read(G/'inputs'/f'GATE_{arm_i}.json')['ct']if p.name.startswith('GATE_NULL')else read(G/'EYE_INPUT.json')['ciphertext'];pairs=[]
  if p.name.startswith('GATE_NULL'):
   from fn1004_plants import PAIRS
   pairs=PAIRS
  cert=certificate(parent,x['ct'],c['permutation'],extra_pairs=pairs);assert cert['label']=='NULL_CERTIFIED'and cert['null_sha256']==c['null_sha256']and cert['parent_sha256']==c['parent_sha256']
 pins=read(R/'PINS1004.json')
 for p,v in pins['files'].items():assert sha(ROOT/p)==v['sha256']
 for v in pins['sources'].values():assert sha(ROOT/v['path'])==v['sha256']
 for p,h in read(R/'BUILD1004.json').items():assert sha(ROOT/p)==h
 if(R/'FREEZE1004.json').exists():
  for p,h in read(R/'FREEZE1004.json')['scripts'].items():assert sha(ROOT/p)==h,('Frozen script changed',p)
 for p in R.glob('*OUTPUT_SEAL1004.json'):
  x=read(p);name=p.name.removesuffix('_OUTPUT_SEAL1004.json');assert sha(G/f'{name}_logical.json')==x['sha256']
 report=dict(passed=True,physical_calls=len(calls),logical_calls=len(logical),witnesses=nw,independently_reencrypted_characters=chars,physical_caps=caps,unresolved_logical_caps=sum(s['cap']for s in logical),classes=dict(classes),all_input_output_hashes=True,legal_domains_and_exact_cribs=True,independent_physical_reencryption=True,all_pins_and_frozen_scripts=True)
 write(R/'RECOUNT1004.json',report)
 full=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and 'cache'not in p.parts and 'tmp'not in p.parts and p.name!='GENERATED_MANIFEST_FULL1004.json':full.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(G/'GENERATED_MANIFEST_FULL1004.json',full);write(R/'GENERATED_MANIFEST1004.json',dict(files=len(full),bytes=sum(x['bytes']for x in full),full_manifest_path=str((G/'GENERATED_MANIFEST_FULL1004.json').relative_to(ROOT)),full_manifest_sha256=sha(G/'GENERATED_MANIFEST_FULL1004.json'),inputs='Read-only1002/991/993 named artifacts and publicbookURLs;933packet only after gate',regeneration='Python3.12;clang++C++17; set PYTHONDONTWRITEBYTECODE=1; run fn1004_prepare.py pins,diagnose;freezeCAPS;fn1004_menus.py;pushMENU;fn1004_campaign.py power;fn1004_freshness.py;fn1004_freeze.py;pushGATE;fn1004_campaign.py generate,gate;fn1004_freshness.py --close;fn1004_campaign.py eye;fn1004_close.py. Scientific calls never overwritten; fresh regeneration requires isolated owned generated directory and historical pin paths. Eye rerun is not authorized by reproduction.',seeds='1004xxxxxx; seeFREEZE1004.json',dependencies='Python3.12stdlib;Appleclang++C++17; noinstallation'))
 clock('stage5_recount_checkpoint',**report)
if __name__=='__main__':main()

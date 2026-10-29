import json,math,hashlib,collections,time
from pathlib import Path
import physical196 as P
B=P.ROOT.parent; OUT=P.OUT
p=json.load(open(B/'protocol.json')); packets=[json.loads(s) for s in open(P.ROOT/'pilot_packets.jsonl')];rows=[json.loads(s)['score'] for s in open(OUT/'own_32.jsonl')]; historical=json.load(open(B/'PILOT.json'))
assert len(packets)==len(rows)==96
prefix=p['framing']['prefix']; lengths=p['framing']['lengths']; groups=[]
for at in range(0,96,3):
 a,b,c=packets[at:at+3];assert [a['id'],b['id'],c['id']]==['WH8','WH2','TB3'] and a['trial']==b['trial']==c['trial'];assert a['pt']==b['pt']==c['pt']
 for name in ('deck','read','actions','S','pairs'):
  assert a['key'][name]==b['key'][name]==c['key'][name]
 for name in ('guard_order','parities','F','N','space'):assert a['key'][name]==b['key'][name]
 assert [len(x) for x in a['pt']]==lengths
 lc=[]
 for i in range(9):
  for j in range(i+1,9):
   x,y=a['S'][i],a['S'][j];n=0
   while n<min(len(x),len(y)) and x[n]==y[n]:n+=1
   lc.append(n)
 assert lc==prefix
 for pt1,pt2 in zip(a['pt'],b['pt']):
  assert P.run(a['key'],pt1)[2]==P.run(b['key'],pt2)[2]
 groups.append(a['trial'])
threshold=p['thresholds'];arms={arm:[x for x in rows if x['id']==arm] for arm in ('WH8','WH2','TB3')};checks={}
for arm,ss in arms.items():
 cell=historical['cells'][arm]; checks[arm]={};assert len(ss)==32
 for name,target in threshold['six_scalar_targets'].items():
  values=[x[name] for x in ss];inside=min(values)<=target<=max(values);assert inside==cell['card']['scalars'][name]['pass'];checks[arm][name]=inside
 for name,target in [('S2',66),('E8',15/66)]:
  vals=[x[name] for x in ss];inside=all(x is not None and math.isfinite(x) for x in vals) and min(vals)<=target<=max(vals);assert inside==cell[name]['inside'];checks[arm][name]=inside
 for name,target in threshold['counter155_targets'].items():
  vals=[x['marginals155'][name] for x in ss];inside=all(x is not None and math.isfinite(x) for x in vals) and min(vals)<=target<=max(vals);assert inside==cell['marginals155'][name]['inside'];checks[arm][name]=inside
 for name in threshold['structure']:
  count=sum(x['hits'][name] for x in ss);entry=cell['card']['structure'][name];assert [count,count]==entry['hits'] and (count>=4)==entry['pass'];checks[arm]['floor_'+name]=count>=4
 assert sum(x['doubles'] for x in ss)==cell['card']['doubles']==0
 for name in ('corner','triple','onset_corner'):
  assert sum(x[name] for x in ss)==cell[name]['hits']
checks['binding']=historical['advance']==False and historical['binding_failed']==['paired_triangle_p>.05'] and historical['decision']=='STOP';assert checks['binding']
# Only explicitly allowed source/spec files are read; other producer pins identify prohibited sources.
allowed=[str(B/n) for n in ('encoders.cjs','physical.py','recount.py','numeric.py','stats.py')]+[str(B.parent.parent/'scripts'/n) for n in ('marathon8b_detector_20261029.cjs','marathon8b_card_20261029.py','idea_marathon_5_20261028.cjs')]
pins=[]
for name in allowed:
 spec=next(x for x in p['pins'] if x['path']==name);blob=Path(name).read_bytes();sha=hashlib.sha256(blob).hexdigest();assert sha==spec['sha256'] and len(blob)==spec['bytes'];pins.append({'path':name,'sha256':sha,'matches':True})
obj={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'paired_groups':len(groups),'group_ids':groups,'same_plaintexts_basekeys_and_wh_extra':True,'all_pair_handoff_ticks_equal':True,'opening_tree':True,'cohort_checks':checks,'checked_pins':pins,'other_pins_not_opened':'Input allowlist excludes books and other source, generated and running outputs; metadata checked only, not file bytes.'}
(OUT/'audit.json').write_text(json.dumps(obj,indent=2)+'\n');print(json.dumps({'groups':len(groups),'cohort_checks':checks,'pins_checked':len(pins)}))

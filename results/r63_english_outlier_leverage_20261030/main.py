import json,pathlib,time,datetime,math
import counters,corner,audits,consumer
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main');pre=json.loads((D/'PRESELECTION.json').read_text());assert json.loads((D/'PILOT.json').read_text())['status']=='RELEASED'
aud=set(pre['audit_16_blocks']);rs={(r['trial'],r['id']):r for r in map(json.loads,open(P/'rows.jsonl')) if r['id'] in consumer.ARMS};counts=0;validated=[];start=time.monotonic();chars=0
out=G/'rows.jsonl'
with out.open('x') as f:
 for line in open(P/'packets.jsonl'):
  p=json.loads(line)
  if p['id'] not in consumer.ARMS:continue
  key=p['trial'],p['id'];r=rs.pop(key);a=counters.sparse(p['S'],p['H']);b=counters.dense(p['S'],p['H'])
  for x,y in zip(a,b):assert x is None and y is None or x is not None and y is not None and abs(x-y)<1e-12,(key,a,b)
  for name,val in zip(('C6','EW_bc'),a):
   original=r[name];assert val is None and original is None or val is not None and original is not None and abs(val-original)<1e-10,(key,name,val,original)
  g=corner.evaluate(p['S'],p['H'])
  for x,y in [('corner','group_corner'),('joint','joint'),('passages','passages'),('extras','extras'),('closures','closures'),('noncommuting','noncommuting'),('triangle_agreements','triangle_agreements'),('triangle_failures','triangle_failures'),('S2','S2'),('doubles','doubles')]:assert g[x]==r[y],(key,x,g[x],r[y])
  if p['trial'] in aud:
   chars+=audits.physical(p);h=audits.discover(p['S']);assert h==p['H'];gh=corner.evaluate(p['S'],h);assert gh==g;assert counters.sparse(p['S'],h)==a;validated.append(list(key))
  v=a[0] if p['id']=='R_6_3' else a[1];row={'trial':p['trial'],'arm':p['id'],'language':p['language'],'book':p['book']['id'],'corner':g['corner'],'C6':a[0],'EW_bc':a[1],'value':v};f.write(json.dumps(row,sort_keys=True,allow_nan=False)+'\n');counts+=1
  if counts%512==0:
   f.flush();print(json.dumps({'carriers':counts,'elapsed_seconds':round(time.monotonic()-start,2),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}),flush=True)
  assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime(2026,10,30,12,41,7,tzinfo=datetime.timezone.utc),'delivery reserve reached'
assert counts==8192 and not rs and len(validated)==32
(G/'audit_receipt.json').write_text(json.dumps({'blocks':pre['audit_16_blocks'],'packets':validated,'physical_chars':chars,'slow_discovery_own_floors_and_both_coordinates':'PASS','count':counts},indent=2)+'\n')
print('RECOUNT_PASS',counts,'secs',time.monotonic()-start,flush=True)

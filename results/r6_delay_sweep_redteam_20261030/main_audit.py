"""Full physical and graph census; separate raw lag count and 16-block rediscovery."""
import datetime,importlib.util,itertools,json,os,pathlib,time
from audit import OLD,loadlines,transducer
from independent import measure
from exporter import ARMS
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';packets=loadlines(OLD/'generated/main/packets.jsonl');jobs=json.loads((OLD/'generated/main/jobs.json').read_text());expected=loadlines(OLD/'generated/main/scores.jsonl');cover=json.loads((D/'MAIN_COVERAGE.json').read_text());slow=set(cover['slow_trials']);original={(r['trial'],r['id']):r for r in expected}
spec=importlib.util.spec_from_file_location('shared_slow_discovery',OLD/'slow_discovery.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def recount(S):
 hit=[0]*64;opp=[0]*64
 for lag in range(1,65):
  for a,b in itertools.combinations(S,2):
   split=0
   while split<min(len(a),len(b)) and a[split]==b[split]:split+=1
   if split>0 and split+lag<min(len(a),len(b)):
    opp[lag-1]+=1;hit[lag-1]+=int(a[split+lag]==b[split+lag])
 return hit,opp
assert len(packets)==len(jobs)==384 and [(p['trial'],p['id']) for p in packets]==[(j['trial'],j['id']) for j in jobs]
outfile=G/'main_rows.jsonl';f=outfile.open('x');diff=[];phys=[];discovery=[];chars=0;started=time.monotonic();slowtime=0
for i,p in enumerate(packets):
 now=datetime.datetime.now(datetime.timezone.utc)
 if now>=datetime.datetime.fromisoformat(os.environ.get('STEP677_DEADLINE','2026-10-30T13:54:12+00:00')):raise TimeoutError('delivery reserve reached')
 if i%6==0:
  block=packets[i:i+6];assert [x['id'] for x in block]==ARMS and len({x['trial'] for x in block})==1
  base=block[0]
  for q in block:
   assert q['pt']==base['pt'] and q['source_hash']==base['source_hash'] and q['source_audit']==base['source_audit'] and q['key']['deck']==base['key']['deck']
  assert all(q['key']['pair_orders']==block[1]['key']['pair_orders'] and q['key']['tapes']==block[1]['key']['tapes'] and q['key']['actions']==block[1]['key']['actions'] for q in block[1:])
 k=p['key']
 for tape,act in zip(k['tapes'],k['actions']):
  perm=list(range(83))
  for a,b in tape:perm[a],perm[b]=perm[b],perm[a]
  if [k['S'][a] for a in perm]!=act:phys.append([p['trial'],p['id'],'action'])
  if k['kind']=='RAIL' and (len(tape)!=6 or len({v for pair in tape for v in pair})!=12 or any((a in range(0,82,2))!=(b in range(0,82,2)) for a,b in tape)):phys.append([p['trial'],p['id'],'rail'])
 if k['kind']=='RAIL' and k['S']!=[(x+1)%83 for x in range(83)]:phys.append([p['trial'],p['id'],'pull'])
 for text,cipher in zip(p['pt'],p['S']):
  chars+=len(text)
  for seq,inv,decode,want in ((text,False,False,cipher),(text,True,False,cipher),(cipher,False,True,text),(cipher,True,True,text)):
   if transducer(k,seq,inv,decode)[0]!=want:phys.append([p['trial'],p['id'],'codec'])
 row=measure(p);h,o=recount(p['S'])
 if (h,o)!=(row['lag_counts'],row['opportunities']):diff.append([p['trial'],p['id'],'independent_recount'])
 ref=original[p['trial'],p['id']]
 if row!=ref:diff.append([p['trial'],p['id'],[name for name in row if row[name]!=ref.get(name)]])
 f.write(json.dumps(row,sort_keys=True,allow_nan=False)+'\n');f.flush()
 if p['trial'] in slow:
  a=time.monotonic();H=m.slow_detect(p['S']);slowtime+=time.monotonic()-a
  if H!=p['H']:discovery.append([p['trial'],p['id'],'maps'])
 if i%6==5:
  print(json.dumps({'utc':now.isoformat(),'packets':i+1,'elapsed_seconds':time.monotonic()-started,'scientific_differences':len(diff),'physical_failures':len(phys),'discovery_failures':len(discovery)}),flush=True)
f.close();r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if not(diff or phys or discovery) else 'DISAGREES','packets':len(packets),'characters':chars,'raw_lag_recounts':len(packets),'slow_trials':sorted(slow),'slow_packets':len(slow)*6,'slow_seconds':slowtime,'elapsed_seconds':time.monotonic()-started,'scientific_differences':diff,'physical_failures':phys,'discovery_failures':discovery};(D/'MAIN_AUDIT_CHECKPOINT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)

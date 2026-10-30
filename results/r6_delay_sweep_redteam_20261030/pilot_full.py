"""Post-rehearsal pilot: physical, independent graph/counters, slow discovery and reports."""
import datetime,importlib.util,json,pathlib,sys,time
from audit import OLD,loadlines,transducer
from independent import measure
from exporter import summary,paired,supplemental,markdown
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';p=loadlines(OLD/'generated/main/packets.jsonl');old={(r['trial'],r['id']):r for r in loadlines(OLD/'generated/main/scores.jsonl')};ts=json.loads((D/'PILOT_CHECKPOINT.json').read_text())['trials'];picked=[q for q in p if q['trial'] in ts];assert len(picked)==48
spec=importlib.util.spec_from_file_location('shared_slow_discovery',OLD/'slow_discovery.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
t0=time.monotonic();slow_seconds=0;rows=[];fails=[];chars=0
for q in picked:
 k=q['key']
 for tape,action in zip(k['tapes'],k['actions']):
  z=list(range(83))
  for a,b in tape:z[a],z[b]=z[b],z[a]
  if [k['S'][i] for i in z]!=action:fails.append([q['trial'],q['id'],'action'])
 for plain,c in zip(q['pt'],q['S']):
  chars+=len(plain)
  if any(transducer(k,inp,inv,dec)[0]!=wanted for inp,wanted,inv,dec in ((plain,c,False,False),(plain,c,True,False),(c,plain,False,True),(c,plain,True,True))):fails.append([q['trial'],q['id'],'physical'])
 r=measure(q);rows.append(r);ref=old[q['trial'],q['id']]
 if r!=ref:fails.append([q['trial'],q['id'],[k for k in r if r[k]!=ref.get(k)]])
 if q['trial'] in (ts[0],ts[4]):
  t=time.monotonic();h=m.slow_detect(q['S']);slow_seconds+=time.monotonic()-t
  if h!=q['H']:fails.append([q['trial'],q['id'],'discovery'])
score_seconds=time.monotonic()-t0;(G/'pilot_rows.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows))
t=time.monotonic();s=summary(rows);c=paired(rows);x=supplemental(rows);md=markdown(s);report_seconds=time.monotonic()-t
(G/'pilot_report.json').write_text(json.dumps({'summary':s,'contrasts':c,'details':x,'markdown':md},sort_keys=True)+'\n')
t=time.monotonic();s2=summary(rows);c2=paired(rows);x2=supplemental(rows);assert s==s2 and c==c2 and x==x2 and md==markdown(s2);rebuild_seconds=time.monotonic()-t
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if not fails else 'FAIL','blocks':ts,'packets':len(rows),'characters':chars,'slow_packets':12,'slow_seconds':slow_seconds,'score_seconds':score_seconds,'bootstrap_report_seconds':report_seconds,'independent_report_rebuild_seconds':rebuild_seconds,'failures':fails};(D/'PILOT_FULL_CHECKPOINT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if fails:sys.exit(1)

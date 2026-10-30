#!/Users/vycdev/eyeloop/venv/bin/python
import collections,json,sys,time
import measure690 as m,pilot690 as p,raw_audit690 as a
for study in ('644','661'):
 p.clock('sample_audit_'+study+'_before');t0=time.monotonic();samples=json.loads((m.G/('sample_'+study+'.json')).read_text());sys.path.insert(0,str(p.ROOT/'results'/p.FOLDERS[study]/'reused611'))
 by={(x['packet']['trial'],x['packet']['id']):x['packet'] for x in samples};counts=collections.Counter();ids=set()
 for n,x in enumerate(samples,1):
  packet,row=x['packet'],x['row'];trial=packet['trial'];ids.add(trial)
  H=a.rediscover(packet['S']);assert H==packet['H'],(study,trial,packet['id'],'rediscovery')
  assert a.audit(packet,row);assert m.reduce_packet(packet,row)
  p.physical(packet,by.get((trial,'R_6_3')));counts[packet['id']]+=1
  if n%len(p.ARMS[study])==0:print(study,'audited',n,flush=True)
 assert len(ids)==16 and len({t%9 for t in ids})==9 and sum(t%9<3 for t in ids)==8
 result={'status':'PASS','study':study,'distinct_blocks':sorted(ids),'per_arm':dict(counts),'packets':len(samples),'independent_passage_raw_floor_lag_graph_and_physical':True,'null_checks':counts['R_6_3_NULL'],'seconds':time.monotonic()-t0}
 (m.D/('SAMPLE_VALIDATION_'+study+'.json')).write_text(json.dumps(result,indent=2)+'\n');p.clock('sample_audit_'+study+'_checkpoint');print(json.dumps(result),flush=True)

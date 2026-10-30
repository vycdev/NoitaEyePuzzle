"""Post-census allocation and fault-sensitivity checks, on synthetic packets."""
import copy,json,collections,pathlib,time,datetime
import census as c,audit,endpoints
P=c.P; blocks=[json.loads(s) for s in (c.SRC/'main/packets.jsonl').open()];book_ids=[1400,1342,5186,11940,13691,13920,36190,7000,45046];counts=collections.Counter()
for b in blocks:
 assert b['book']['id']==book_ids[b['trial']%9];assert endpoints.audit(b)==1027;counts[b['trial']%9]+=1
assert [counts[i] for i in range(9)]==[11,11,10,6,6,5,5,5,5]
b=blocks[0];packet=b['carriers'][0];r=c.row(b,packet);h,o,cov=audit.recount(packet['S'],packet['pt']);faults={}
for field in ('lag_counts','opportunities'):
 x=copy.deepcopy(r);x[field][0]+=1;faults[field]=(x[field] != (h if field=='lag_counts' else o));assert faults[field]
for field in ('covered','denominator'):
 x=copy.deepcopy(r);x['coverage']['16'][field]+=1;faults['coverage_'+field]=x['coverage']!=cov;assert faults['coverage_'+field]
for index in (24,25):
 x=copy.deepcopy(b);x['carriers'][0]['pt'][0][index]=999
 try:c.source_check(x);ok=False
 except AssertionError:ok=True
 faults['source_'+str(index)]=ok;assert ok
assert c.joint([None,True]) is None and c.joint([None,False]) is False and c.joint([]) is True
out={'status':'PASS','book_ids':book_ids,'book_block_counts':[counts[i] for i in range(9)],'faults_detected':faults,'empty_joint':'vacuously true; empty census is MISSING_MAIN','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};(P/'ADDITIONAL_CHECKS.json').write_text(json.dumps(out,indent=2)+'\n');print(out)

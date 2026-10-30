"""New complete disjoint comparator and input-only selector empty rebuild."""
import copy,json
from pathlib import Path
import audit as A, factory as F, pipeline as P, comparator as C, selector as T
D=Path(__file__).resolve().parent/'generated'
def route(path):
 ids=list(range(430000000,430000008));qs,ss,_=P.construct(path,ids,F.Books(),'development')
 for name,rows in [('carrier_packets.jsonl',qs),('carrier_scores.jsonl',ss)]:
  arranged=[dict(id=q['id'],trial=q['trial'],**{k:v for k,v in q.items() if k not in ('id','trial')}) for q in rows]
  (path/name).write_bytes(b''.join(F.jsbytes(q)+b'\n' for q in arranged))
 pkt=T.select(path/'carrier_packets.jsonl',ids,P.digest(path/'carrier_packets.jsonl'));scores=T.select(path/'carrier_scores.jsonl',ids,P.digest(path/'carrier_scores.jsonl'))
 r=A.match(qs,ss,pkt,scores,ids);assert r['status']=='MATCH' and r['physical_matched']==r['full_matched']==8
 P.finish_comparison(path,qs,ss,r)
 for field in ('source_hash','key_hash'):
  bad=copy.deepcopy(qs);bad[0][field]='0'*64
  assert A.match(bad,ss,pkt,scores,ids)['status']=='DISCREPANCY'
 bad=copy.deepcopy(ss);bad[0]['S2']+=1
 assert A.match(qs,bad,pkt,scores,ids)['status']=='DISCREPANCY'
 for status in ('MATCH','DISCREPANCY','INCOMPLETE','UNKNOWN'):
  prose=P.scientific_report(status,qs,ss,dict(rows=[]));assert 'Status: '+status in prose
 P.save(path/'rehearsal.json',dict(status='PASS',eight=True,hash_and_score_faults=True,all_verdicts=True))
 return qs,ss
P.clock('new semantic selector and report rehearsal')
a,b=route(D/'rehearsal_a');c,d=route(D/'rehearsal_b');r=P.deterministic_rebuild(D/'rehearsal_a',D/'rehearsal_b');P.save(Path(__file__).resolve().parent/'REHEARSAL.json',r)
P.clock('new semantic full route and empty rebuild checkpoint')

"""Post-census instrument completion; not a pre-pilot control."""
import copy,json,pathlib,sys
import cert501 as C
import run501 as R
P=pathlib.Path(__file__).resolve().parent;D=P/'generated/posthoc_instrument';D.mkdir(exist_ok=False)
S=[list(range(5)) for _ in range(3)]
H=[R.passage(0,1,0,0,5,S) for _ in range(18)]
yes=C.compute(S,H);no=C.compute(S,H[:17]);C.verify(S,H,yes);C.verify(S,H[:17],no)
# Serialize a rehashed false certificate, then verify it against its original S,H.
false=copy.deepcopy(yes);false['witnesses'][0]=[0,1];C.write(D/'false_certificate.jsonl',[false]);bad_hash=C.digest(D/'false_certificate.jsonl')
try:C.verify(S,H,C.read(D/'false_certificate.jsonl')[0]);raise RuntimeError('accepted forged witness')
except AssertionError:pass
rows=[]
for arm in ('K0','SUM83','AFF83','HASH8','TAB83','LCG82'):
 for ctrl in (False,True):
  for i in range(32):
   # Exact graph-derived passage values, injected other floors isolate loss.
   graph=copy.deepcopy(no if arm=='HASH8' else yes);graph.update(extras=13,max_offsets=4,noncommuting=119,triangle_agreements=25,triangle_failures=0)
   hits=C.hits(graph);rows.append(dict(id=arm+('_NULL' if ctrl else ''),trial=i,graph=graph,hits=hits,joint=all(hits.values()),S2=60,E8=.2,doubles=0))
C.write(D/'certificates.jsonl',rows);actual=C.read(D/'certificates.jsonl')
assert sum(not r['hits']['passages'] for r in actual if r['id']=='HASH8')==32
agg=R.aggregate(actual,True);assert agg['HASH8']['floor_hits']['passages']==0 and agg['HASH8']['joint_count']==0 and agg['HASH8']['verdict']=='NONE'
assert agg['K0']['joint_count']==32
report=R.render(agg);(D/'report.txt').write_text(report)
mut=report.replace('floors=0,32,32,32,32,32','floors=32,32,32,32,32,32',1);assert mut!=report
(D/'false_report.txt').write_text(mut);report_hash=C.digest(D/'false_report.txt');assert (D/'false_report.txt').read_text()!=R.render(R.aggregate(C.read(D/'certificates.jsonl'),True))
empty=D/'empty_rebuild';empty.mkdir();C.write(empty/'certificates.jsonl',rows);(empty/'report.txt').write_text(R.render(R.aggregate(C.read(empty/'certificates.jsonl'),True)))
assert C.digest(empty/'certificates.jsonl')==C.digest(D/'certificates.jsonl') and (empty/'report.txt').read_text()==report
(P/'POSTHOC_CONTROL.json').write_text(json.dumps(dict(groups_detected=32,forged_certificate_sha256=bad_hash,forged_report_sha256=report_hash,empty_rebuild_equal=True,warning='Executed after census; other graph fields are injected to isolate passage-floor loss; does not repair pre-pilot chronology.'),indent=2)+'\n')

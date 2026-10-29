import json,time
from pipeline import *
clock('main start')
seal=json.loads((P/'STUDY_SEAL.json').read_text());assert seal['status']=='PASS'
for name,pin in seal['files'].items():assert sha(P/name)==pin['sha256']
ids=json.loads((G/'main_ids.json').read_text());assert len(ids)==128
start=time.monotonic();runnode(G/'main_ids.json',G/'main_packets.jsonl');gen=time.monotonic()-start
start=time.monotonic();make_scores(G/'main_packets.jsonl',G/'main_scores.jsonl');validation=validate(G/'main_packets.jsonl',G/'main_scores.jsonl',ids);elapsed=time.monotonic()-start
# Close the complete stream before computing tied floors, summaries or inference.
dump(P/'CLOSED_STREAM_SEAL.json',{'packets_sha256':sha(G/'main_packets.jsonl'),'scores_sha256':sha(G/'main_scores.jsonl'),'packet_bytes':(G/'main_packets.jsonl').stat().st_size,'score_bytes':(G/'main_scores.jsonl').stat().st_size,'groups':128,'packets':384,'validation':validation,'generation_seconds':gen,'validation_seconds':elapsed,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
clock('main stream closed')
z=aggregate(read(G/'main_scores.jsonl'),True);dump(P/'SUMMARY.json',z);finalizer(G/'main_scores.jsonl',z,True)
clock('main inference checkpoint')

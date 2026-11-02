from common891 import *
clock('artifact_receipt_before')
manifest=[]
for p in sorted(G.rglob('*')):
 if p.is_file():manifest.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
write(D/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(p['bytes']for p in manifest),regeneration='REPRODUCE.md',bulk='synthetic sources, keys, packets, serialized rows, key jobs, logs and task-local cache',raw_Eye=False,refreshed_after_all_worker_logs_closed=True))
clock('artifact_receipt_complete',files=len(manifest),bytes=sum(p['bytes']for p in manifest))

"""Index the retained ignored data using only W655 exact paths."""
from draws import *

files=['input','first','penalty-input','thresholds','penalty-output','penalty-cpu','greedy.inc']
for name in ['direct','corrected']:
    files+=[name,'probe_'+name,'cpu_'+name,'blind_'+name,'shared_'+name]
items={f:pin(BULK/f) for f in files}
write(OUT/'bulk.json',dict(files=items,discarded=['first'],total=sum(x['size'] for x in items.values())))

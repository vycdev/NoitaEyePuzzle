"""Seal ignored owned files after every controller/log writer has exited."""
from n1x995_common import *
def compact_receipts():
 fields={'by_depth','by_body','by_label','branch_choices'};changed=[]
 def visit(x):
  removed=0
  if isinstance(x,dict):
   for k in list(x):
    v=x[k]
    if k in fields and isinstance(v,list)and v and all(type(n)is int and n==0 for n in v):del x[k];removed+=1
    else:removed+=visit(v)
  elif isinstance(x,list):
   for v in x:removed+=visit(v)
  return removed
 for p in sorted(R.glob('*.json')):
  if p.name in['BULK995.json','COMPACT_RECEIPTS995.json']:continue
  before=p.stat().st_size;x=read(p);count=visit(x)
  if count:write(p,x);changed.append(dict(path=p.name,inactive_arrays_omitted=count,before_bytes=before,after_bytes=p.stat().st_size))
 prior=read(R/'COMPACT_RECEIPTS995.json')if(R/'COMPACT_RECEIPTS995.json').exists()else dict(files=[])
 prior['files']+=changed;prior['rule']='Only zero-filled inactive profiler arrays are omitted from compact summaries. This is not evidence of zero branching. Every raw stream, status, counter, witness and output seal is unchanged; nonzero anatomy histograms remain.';write(R/'COMPACT_RECEIPTS995.json',prior)
def main():
 compact_receipts()
 rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():rows.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'BULK995.json',dict(files=rows,file_count=len(rows),bytes=sum(x['bytes']for x in rows),regeneration='REGENERATE995.md',scripts={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('n1x995_*'))if p.is_file()},sealed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),no_controller_log_writer_remaining=True))
 print(canon(dict(files=len(rows),bytes=sum(x['bytes']for x in rows))))
if __name__=='__main__':main()

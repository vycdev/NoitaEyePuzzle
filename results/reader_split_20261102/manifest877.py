"""Run without redirecting stdout into generated, after all workers/logs close."""
from common877 import *
if __name__=='__main__':
 x=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and not p.is_symlink()and'/cache/'not in str(p)and'/tmp/'not in str(p):x.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(D/'GENERATED_MANIFEST.json',dict(files=x,regeneration='REPRODUCE.md',bulk_ignored=True,closed_logs=True));checkpoint('manifest_complete',files=len(x),bytes=sum(y['bytes']for y in x))

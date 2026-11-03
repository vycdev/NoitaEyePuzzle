"""Verify the completed bulk manifest without writing into generated storage."""
from lfnm984_common import *
def main():
 manifest=read(R/'BULK_MANIFEST984.json');seen=set();total=0
 for shard in manifest['shards']:
  p=R/shard['path'];assert sha(p)==shard['sha256'];lines=p.read_text().splitlines();assert len(lines)==shard['files']
  for line in lines:
   h,n,name=line.split('\t');assert name not in seen;seen.add(name);q=G/name
   assert q.stat().st_size==int(n)and sha(q)==h,(name,'manifest mismatch');total+=int(n)
 assert seen=={str(p.relative_to(G))for p in G.rglob('*')if p.is_file()}
 assert len(seen)==manifest['files']and total==manifest['bytes']
 write(R/'ARTIFACT_VERIFY984.json',dict(passed=True,files=len(seen),bytes=total,shards=len(manifest['shards']),manifest_sha256=sha(R/'BULK_MANIFEST984.json')))
 print(canon(dict(manifest_pass=True,files=len(seen),bytes=total)),flush=True)
if __name__=='__main__':main()

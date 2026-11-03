"""Stage3e custody snapshot; hash owned bulk before Stage4, no model search."""
from m63r955_common import *
def main():
 clock('stage3e_manifest_before');fr=read(R/'EYE_GX_FREEZE.json');p='scripts/m63r955_snapshot.py';assert sha(ROOT/p)==fr['files'][p];assert subprocess.check_output(['git','show','origin/main:'+p])==(ROOT/p).read_bytes(),'SNAPSHOT_NOT_PUSHED'
 t=time.monotonic();rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and not any(s in('tmp','cache')for s in p.relative_to(G).parts):rows.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST_STAGE3E.json',dict(rows=rows,bulk_ignored=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),stage='3e',scope='Own generated files only. Captured within the pushed Stage3e release; Stage4 reuses this manifest without reopening Eye arrays.'))
 charge('stage3e_manifest',time.monotonic()-t);clock('stage3e_manifest_checkpoint')
if __name__=='__main__':main()

"""Seal ignored files after all experiment/check log writers have exited.

Run without redirecting stdout into generated storage. The manifest excludes
itself, so this last metadata action has no circular or still-open log hash.
"""
from clrt992_common import *

def main():
    assert read(R/'RECOUNT992.json')['passed']
    manifest={str(p.relative_to(ROOT)):dict(sha256=sha(p),bytes=p.stat().st_size)
              for p in G.iterdir() if p.is_file() and p.name!='BULK_MANIFEST992.json'}
    write(G/'BULK_MANIFEST992.json',manifest)
    assert all(sha(ROOT/p)==v['sha256'] for p,v in manifest.items())
    write(R/'BULK992.json',dict(files=len(manifest),bytes=sum(x['bytes'] for x in manifest.values()),
          manifest_path=str((G/'BULK_MANIFEST992.json').relative_to(ROOT)),manifest_sha256=sha(G/'BULK_MANIFEST992.json'),
          utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),all_hashes_verified=True,
          regenerate='See ENGINE_SPEC992.md; historical packets read-only in lane2. Run clrt992_bulk.py last, without redirecting its output into generated storage.'))
    print('BULK_SEAL_PASS',len(manifest))

if __name__=='__main__':main()

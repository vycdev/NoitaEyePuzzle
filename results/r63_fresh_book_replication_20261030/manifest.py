"""Refresh only owned compact/bulk manifests, after final validation."""
from common import *
def main():
    files=[dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(G.rglob('*')) if p.is_file()]
    put(D/'GENERATED_MANIFEST.json',dict(status='PASS',files=files,total_bytes=sum(x['bytes'] for x in files),file_count=len(files),scope='Only own generated directory; no prior corpus/factory/result mutated'))
    notes=[ROOT/'notes/R63_FRESH_BOOK_REPLICATION_20261030.md',ROOT/'notes/pending/step707_IDEAS_ROWS.md']
    owned=[p for p in sorted(D.iterdir()) if p.is_file() and p.name!='ARTIFACT_MANIFEST.json']+notes
    put(D/'ARTIFACT_MANIFEST.json',dict(status='PASS',files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in owned]))
    print('manifest',len(files),'bulk;',len(owned),'compact files')
if __name__=='__main__':main()

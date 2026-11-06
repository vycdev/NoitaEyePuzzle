"""Verify exact inherited source and cached-screen dependencies at startup commits."""
from rc1140_common import *
def main():
 clock('stage4_transitive_preservation_before');heads={r['lane']:r['head'] for r in read(G/'reservation_inventory.json')['heads']};specs=[(2,'scripts/cy1135_models.py'),(2,'scripts/cy1135_round2_models.py'),(2,'scripts/em1133_source.py'),(2,'scripts/cy1135_source.py'),(2,'scripts/rt1065_screen.py'),(2,'scripts/rt1065_native.cpp'),(3,'scripts/rj1130_models.py')];rows=[]
 for lane,rel in specs:
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');original=subprocess.check_output(['git','show',heads[lane]+':'+rel],cwd=root);actual=pin(root/rel);assert actual['sha256']==hashlib.sha256(original).hexdigest() and actual['bytes']==len(original);rows.append(dict(lane=lane,startup_commit=heads[lane],file=actual,unchanged=True))
 caches=[]
 for row in read(R35/'SCREEN_INITIAL_COMPLETE_1135.json')['details']:
  p=row['file'];actual=pin(ROOT/p['path']);assert actual==p;caches.append(actual)
 write(R/'TRANSITIVE_PRESERVATION1140.json',dict(status='PASS',public_source_dependencies=rows,cached_screen_files=caches,scope='Exact inherited public rule/source/null-detector definitions equal their committed startup blobs. Both complete1135screen caches match the committed producer SHA256/size pins. No protected path or private answer is inspected.'))
 clock('stage4_transitive_preservation_complete',sources=len(rows),screen_caches=len(caches))
if __name__=='__main__':main()

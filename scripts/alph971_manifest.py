"""Manifest task-owned ignored artifacts; never enumerate another task tree."""
from alph971_common import *
def main():
 rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():rows.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(rows=rows,total_bytes=sum(r['bytes']for r in rows),dependencies='Python3.12, numpy; clang++ for optional native rebuild. One numerical worker/thread; no packages installed.',regeneration='Use a new owned output root and new UTC start; preserve all original receipts. alph971_setup.py documents991 historical pin checks and copies the authenticated969 binaries. Rebuild optional dylibs from pinned scripts/alph969_short.cpp, alph969_audit.cpp, alph969_ring.cpp, and alph969_null_kernel.cpp plus alph969_null_detect.cpp with clang++ -O3 -std=c++17 -dynamiclib. alph971_freshness.py fetches publishedM66 URLs; alph971_gate.py freezes and solves only fresh synthetic K1/A29 data with seeds971310000+i/971320000+i/971330000+i. alph971_close.py only recounts existing sealed outputs. Never rerun alph971_eye.py or any earlier Eye runner: all30 step971 production authorizations are consumed after this task.',Eye_authorization_reusable=False))
 print(canon(dict(artifacts=len(rows),bytes=sum(r['bytes']for r in rows))))
if __name__=='__main__':main()

"""Commit compact owned-bulk commitments and a source/packet replay plan."""
from bm1203_common import *
def main():
 clock('closeout_manifest');plans=[]
 for p in sorted((G/'inputs').glob('descriptor_*.json')):plans.append(read(p)|dict(tag=p.stem[len('descriptor_'):]))
 dump('SYNTHETIC_REPLAY_PLAN1203',dict(packets=plans,source=pin(R/'SOURCES1203.json'),models=pin(R/'BASEMEM1203.json'),Eye_inputs=0,scope='Every in-step pilot/tail source/key packet. Answer bytes regenerated only; never a new R or Eye call.'))
 rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():rows.append(pin(p))
 dump('GENERATED_MANIFEST1203',dict(files=rows,files_count=len(rows),total_bytes=sum(p['bytes']for p in rows),regenerate_sources_and_packets=[PY,'-B','scripts/bm1203_regenerate.py'],regenerate_native_engines=[PY,'-B','scripts/bm1203_regenerate_native.py'],native_build='/usr/bin/clang++ -O3 -std=c++17 -pthread scripts/bm1203_solver.cpp -o generated/bm1203/bm1203_solver; supervisor command and input/cap stored in owned per-call resource receipts.',original_pilots=[dict(name=n,command=[PY,'-B','scripts/bm1203_pilot.py',n],cap_each=1800)for n in read(R/'PILOT_FREEZE1203.json')['order']],dependencies='Python3.12, NumPy, macOS libproc, clang++C++17; one numerical worker and one library thread. Public book hashes/URLs inSOURCES1203; source/key seeds and opaque answer/packet commitments inSYNTHETIC_REPLAY_PLAN1203. No other-clone writes or Eye import needed.',historical_receipts='R-return bytes, timing/RSS/PID/log/checkpoint receipts and native binaries are committed only by SHA/size, not claimed byte-reproducible. Regeneration never relaunches a gate/Eye call. Original script invocations and fixed input serialization reproduce the synthetic experiment if explicitly rerun under a new namespace/task; caps remain load-dependent.'))
 print('MANIFEST',len(rows),sum(p['bytes']for p in rows),flush=True)
if __name__=='__main__':main()

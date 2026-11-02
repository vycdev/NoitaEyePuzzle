"""Replay the witness through the retained job-identical native library."""
from b2_redteam937_common import *
import ctypes as C
t=time.monotonic();e=provision();src=ROOT/D918/'generated/search918.dylib';dst=G/'search918_original.dylib';shutil.copyfile(src,dst)
assert sha(dst)==sha(JOB/D918/'generated/search918.dylib')
n=e.Native();old=n.lib;original=C.CDLL(str(dst))
for name in ['init898','labels898','search898','eval898','limitsearch898','wordmodel904','wordstats904']:
 getattr(original,name).argtypes=getattr(old,name).argtypes
n.lib=original;n.current=None
x=read(G/'boundary_witness.json');z=n.evaluate(x['ciphertext'],x['key']);accepted=e.accepts_v3(e.features_v3(x['plaintext'],27),e.RULE,27)
assert accepted and not z['legal'] and z['matched']==1027
write(R/'ORIGINAL_BINARY_REPLAY.json',dict(label='PRUNE_UNSOUND',binary_sha256=sha(dst),identical_to_running_job_binary=True,complete_final_oracle_accepts=accepted,native_retains=z['legal'],native_score=z['score'],matched=z['matched'],seconds=time.monotonic()-t))
charge('job_identical_binary_boundary_replay',time.monotonic()-t)

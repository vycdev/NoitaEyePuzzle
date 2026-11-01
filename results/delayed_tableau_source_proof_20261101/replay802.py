print('ENTRY802 fixed-artifact-replay',flush=True)
import faulthandler
faulthandler.enable()
import sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import audit802 as A
print('READY802 fixed-artifact-replay',flush=True)
# Fixed deterministic artifacts only. Run in a fresh checkout with empty own generated/full and generated/rebuild.
started=time.monotonic();A.verify_frozen();A.full('generated/full',False);A.full('generated/rebuild',True)
assert time.monotonic()-started<3600
print('Fixed tables and supplied-key fixtures reproduced; no new source/key draws or search.',flush=True)

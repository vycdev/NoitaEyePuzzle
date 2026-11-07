"""Serial stage driver, each scientific stage independently checkpointed."""
from np1174_common import *
for stage in ('stage2','stage3','forecast','stage4'):
 clock('driver_before_'+stage)
 p=subprocess.run([PY,str(ROOT/f'scripts/np1174_{stage}.py')])
 if p.returncode:raise RuntimeError(f'{stage} failed with{p.returncode}; correct implementation before continuing')

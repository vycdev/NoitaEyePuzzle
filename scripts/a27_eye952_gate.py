#!/usr/bin/env python3
"""Path-only launch of unchanged946 program; all work is owned952 storage."""
from a27_eye952_common import *
import runpy
setup()
if __name__=='__main__':
 rule=sys.argv[sys.argv.index('--rule')+1];mode=sys.argv[sys.argv.index('--mode')+1];stage='gate_'+rule+'_'+mode
 save(G/f'OWN_PROCESS_{rule}_{mode}.json',dict(pid=os.getpid(),parent_pid=os.getppid(),rule=rule,mode=mode,owned_step=952,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 checkpoint(stage+'_before');t=time.monotonic()
 try:runpy.run_path(str(ROOT/'scripts/a27_speed946_longjob.py'),run_name='__main__')
 finally:
  elapsed=time.monotonic()-t
  # Full coordinator elapsed plus every native worker call is conservative,
  # charging overlap and coordinator waiting instead of undercounting workers.
  native=0.
  if mode in ('all','run'):
   for p in (G/f'gate_{rule}'/'chunks').glob('*/*.json'):
    if not p.name.endswith('.seal.json'):native+=read(p)['result']['seconds']
  charge(stage,elapsed+native,elapsed_seconds=elapsed,native_extra_seconds=native);checkpoint(stage+'_after')

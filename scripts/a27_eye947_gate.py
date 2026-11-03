#!/usr/bin/env python3
"""Path-only launch of the byte-pinned946 program, unchanged via runpy."""
from a27_eye947_common import *
import runpy
setup()
if __name__=='__main__':
 stage='gate_'+sys.argv[sys.argv.index('--rule')+1]+'_'+sys.argv[sys.argv.index('--mode')+1]
 checkpoint(stage+'_before');t=time.monotonic()
 try:runpy.run_path(str(ROOT/'scripts/a27_speed946_longjob.py'),run_name='__main__')
 finally:charge(stage,time.monotonic()-t);checkpoint(stage+'_after')

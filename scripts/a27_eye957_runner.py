#!/usr/bin/env python3
"""Path-only launch of947 validation/runner, with owned paths and task accounting.
The legacy9000-used guard receives total_used-5400, exactly implementing957's
14400-second outer budget. Search, null, acceptance and900s caps are unchanged.
"""
import a27_eye957_common as own
from a27_eye957_common import *
import runpy
setup()
if __name__=='__main__':
 mode=sys.argv[1];rule=sys.argv[2]if len(sys.argv)>2 else None
 own.LEGACY_BUDGET_VIEW=True
 if mode=='validate':
  sys.argv=['a27_eye947_validate.py',rule]
  runpy.run_path(str(ROOT/'scripts/a27_eye947_validate.py'),run_name='__main__')
 elif mode in ('frame','eye'):
  sys.argv=['a27_eye947_eye.py',mode]+(['--rule',rule]if mode=='eye'else[])
  runpy.run_path(str(ROOT/'scripts/a27_eye947_eye.py'),run_name='__main__')
 else:raise ValueError(mode)

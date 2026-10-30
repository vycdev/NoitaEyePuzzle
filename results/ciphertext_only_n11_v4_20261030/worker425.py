"""Execute a frozen solver module with task-local I/O; no search edits."""
import runpy
import sys
import os
import common425
common425.install()
try:
    os.nice(5)
except PermissionError:
    pass  # Sandbox may forbid even lowering this own worker's priority.
name = sys.argv.pop(1)
assert name in ('solver349.py','solver_single349.py')
sys.argv[0] = str(common425.FROZEN/name)
runpy.run_path(sys.argv[0],run_name='__main__')

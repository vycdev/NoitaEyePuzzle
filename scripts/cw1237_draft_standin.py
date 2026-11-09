"""Synthetic-only checkpoint rehearsal child; no puzzle input."""
from cw1237_common import *
x=read(sys.argv[1]);time.sleep(x['sleep_seconds']);write(sys.argv[2],dict(status='UNSAT',seconds=x['sleep_seconds'],synthetic=True,id=x['id']))

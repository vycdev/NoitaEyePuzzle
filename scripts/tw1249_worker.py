"""Foreground-owned worker adapter. Solver files themselves are immutable."""
import os,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];g=root/'generated/tw1249'
if sys.argv[1]=='old':
 sys.path.insert(0,str(g/'frozen'))
 import tc1245_common as c
 c.G=g
 os.environ.update(TMPDIR=str(g/'tmp'),TMP=str(g/'tmp'),TEMP=str(g/'tmp'),PYTHONPYCACHEPREFIX=str(g/'cache'))
 from tc1245_sat import MatrixWords
 MatrixWords(c.read(sys.argv[2]),sys.argv[3]).run()
else:
 sys.path.insert(0,str(g/'frozen/new'))
 from tw1249_solver import solve
 from tw1249_common import read,write
 write(sys.argv[3],solve(read(sys.argv[2]),sys.argv[3]))

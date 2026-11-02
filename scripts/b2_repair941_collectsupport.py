"""Independent collector utilities; no production model/codec/scorer imports."""
from b2_repair941_common import ROOT,R,L,canon,digest,now,read,sha,write
from pathlib import Path
JOB=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-b2_a27_r2_gate')
GATE_DIR=Path('results/b2_engine_repair_20261102')
D917=Path('results/small_key_longjob_20261102')
GATE_SHA=None;MANIFEST_SHA=None
RULE_SHA='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5) for i in range(9) for j in range(i+1,9)]

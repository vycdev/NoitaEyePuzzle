"""Owned-storage adapter for the source-disjoint TCLADDER restart.

The decoder, plant law, LM mathematics and budgets retain their frozen bytes.
Only bookkeeping paths and fresh source/seed reservations change.
"""
from tq1283_common import *
G=G/'v2';R=R/'v2'
for d in ('tmp','cache','books','inputs','answers','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
defs(ROOT/'scripts/tq1283_common.py',{'write','dump','event','clock','checkpoint'},globals())

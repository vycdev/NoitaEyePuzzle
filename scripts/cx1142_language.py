"""Pinned A27 v3 scorer, task-owned resource setup only."""
from cx1142_common import *
import numpy as np
_MODEL=None
def locate_exact(rel):
 for root in [ROOT,ROOT.with_name('NoitaEyePuzzle'),ROOT.with_name('NoitaEyePuzzle-lane2')]:
  p=root/rel
  if p.is_file():return p
 raise FileNotFoundError(rel)
defs(ROOT/'scripts/cf1132_language.py',{'model','score'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
_SELECTOR=None

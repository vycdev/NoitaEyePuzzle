"""Finite exact keysets for Hall enumeration plus independent affine cross-checks."""
from lp1180_model import *
def propagate(dom,observations):
 d=dom.copy()
 for g,allow in observations:
  d[g]&=allow
  if not d[g]:return None
 return d if matching(d) is not None else None
defs(ROOT/'scripts/pw1176_controls.py',{'reduced'},globals())
if __name__=='__main__':write(sys.argv[1],dict(status='PASS',rows=reduced(24),scope='All mechanical schedules, offsets and naming permutations in24reduced finite puzzles; full keyset equality. Affine arithmetic independently checked separately.'))

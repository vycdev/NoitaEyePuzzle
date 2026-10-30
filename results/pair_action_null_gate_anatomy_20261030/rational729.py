from census729 import *
from fractions import Fraction
from validate710 import bfs

def audit():
 checkpoint('rational_before');ids=set(json.loads((D/'PREASSIGN.json').read_text())['slow_blocks']); rows={(r['trial'],r['id']):r for r in (json.loads(x) for x in (OLD/'generated/main/rows.jsonl').open()) if r['trial'] in ids};n=0;maxerr=0
 for p in (json.loads(x) for x in (OLD/'generated/main/packets.jsonl').open()):
  if p['trial'] not in ids:continue
  r=rows[p['trial'],p['id']]; bodies=[collections.Counter(s[o:]) for s,o in zip(p['S'],C.OPEN)];ns=[len(s)-o for s,o in zip(p['S'],C.OPEN)];N=sum(ns);counts=sum(bodies,collections.Counter());b=Fraction(83*sum(v*v for v in counts.values())-N*N,N)
  c=Fraction(2*sum((83*bodies[i][a]-ns[i])*(83*bodies[j][a]-ns[j]) for i in range(9) for j in range(i+1,9) for a in range(83)),83*N)
  maxerr=max(maxerr,abs(float(b)-r['b']),abs(float(c)-r['C6']));assert math.isclose(float(b),r['b'],rel_tol=1e-12,abs_tol=1e-10) and math.isclose(float(c),r['C6'],rel_tol=1e-12,abs_tol=1e-10)
  assert bfs(p['H'])=={k:r[k] for k in ('R','J','M','component_histogram')};n+=1
 assert n==96;save('RATIONAL_AUDIT.json',dict(status='PASS',blocks=sorted(ids),carriers=n,scalars=['b','C6'],method='integer/Fraction arithmetic, independent body counts and BFS graph',max_float_error=maxerr));checkpoint('rational_after')
if __name__=='__main__':audit()

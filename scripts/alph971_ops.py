"""Task-owned frozen searches, independent recensus, and report-only depths."""
from alph971_common import *
import alph971_shortmodel as short
import alph971_ring as ring
from alph971_audit import census,compare as shortcompare
def solve(inp):return short.solve(inp,cap=120)if inp['model']in SHORT else ring.solve(inp,cap=120)
def physical(m,A,k,p):return short.physical(m,k,p)if m in SHORT else ring.physical(m,A,k,p)
def keyorder(h):
 k=h['key'];return tuple(k['w'])+(k['mul'],k['off'])if isinstance(k,dict)else tuple(k)
def ring_independent(inp):
 """Separate scalar Python encoder-inverse over every numeric (u,v,q)."""
 A=len(ALPH[inp['alphabet']]);m=inp['model'];ct=inp['ciphertext'];hits=[];depths=[0]*9;t=time.monotonic();tested=0
 for u in range(A):
  for v in range(A):
   order=[u]+([v]if v!=u else[])+[a for a in range(A)if a!=u and a!=v]
   cards=[]
   for a in order:cards.extend(range(a,83,A))
   if m=='K1':route=list(range(83))
   elif m=='K2':route=list(range(0,83,2))+list(range(81,0,-2))
   elif m=='R1':route=list(range(0,83,3))+list(range(82,0,-3))+list(range(2,83,3))
   else:route=[i*i*i%83 for i in range(83)]
   pos=[0]*83
   for i,r in enumerate(route):pos[cards[r]]=i
   inv={}
   for r,a in enumerate(order):
    d=r+1 if m=='K1'else 3*r+1 if m=='K2'else(r+1)**2 if m=='R1'else(r+1)**3
    inv[d%83]=a
   for q in range(83):
    tested+=1;pt=[];allok=True
    for b,row in enumerate(ct):
     prev=q;text=[]
     for y in row:
      x=pos[y];a=inv.get((x-prev)%83)
      if a is None:break
      text.append(a);prev=x
     depths[b]=max(depths[b],len(text));allok=allok and len(text)==len(row);pt.append(text)
    if allok:hits.append(dict(key=[u,v,q],plaintext=pt))
 assert tested==A*A*83
 return dict(status='EXHAUSTIVE',legal=len(hits),hits=hits,depths=depths,tested=tested,seconds=time.monotonic()-t)
def compare(inp,out):
 if inp['model']in SHORT:return shortcompare(inp,out,cap=120)
 other=ring_independent(inp);assert other['hits']==out['hits']and other['depths']==out['depths'];assert out['status']=='EXHAUSTIVE'
 return dict(label='PASS',legal=other['legal'],depths=other['depths'],tested=other['tested'],seconds=other['seconds'],independence='Separate scalar Python paths; direct chronological inverse, independent complete key loops and deck construction.')
def diagnostic(inp,out):
 if inp['model']in RING:return dict(depths=out['depths'],exact=[True]*9,kind='FULL_DOMAIN_MAXIMA')
 rows=[]
 for b in range(9):
  r=census(inp,cap=3,onlybody=b,collect=False);rows.append(dict(body=b,depth=r['depths'][b],exact=r['status']=='EXHAUSTIVE',capped=r['capped'],seconds=r['seconds'],nodes=r['nodes']))
 return dict(depths=[r['depth']for r in rows],exact=[r['exact']for r in rows],kind='MAXIMA_WHEN_EXHAUSTIVE_ELSE_LOWER_BOUNDS',rows=rows)
def runtime_files():
 return{str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('alph971_*.py'))if p.name not in ['alph971_close.py']}
def pushed(p):assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes(),('FREEZE_NOT_PUSHED',p.name)

"""Nine-body indexing and last-symbol challenge, reduced exact key census."""
from m67_974_common import *
import m67_974_models as M
import m67_974_search as S
from m67_974_recount import recount

def main():
 clock('geometry_control_before');wl=['alpha','alpine','beta','betas','delta','deltas','gamma','gamut','kirja','kirjoitus','sana','sanasto'];rows=[]
 for j,m in enumerate(M.IDS):
  rng=random.Random(974190000+j);pt=[[rng.randrange(3)for _ in range(13+i%3)]for i in range(9)];k=M.drawkey(974191000+j,len(wl),3);ct=M.encode(m,k,pt,wl,11,3);changed=[r[:]for r in ct]
  for y in range(11):
   changed[-1][-1]=y
   if M.decode(m,k,changed,wl,11,3,False)is None:break
  assert M.decode(m,k,changed,wl,11,3,False)is None
  for kind,c in [('PLANT',ct),('LAST_BODY_LAST_SYMBOL_CHALLENGE',changed)]:
   o=S.census(m,c,wl,11,3,3);b=S.census(m,c,wl,11,3,3,brute=True);z=recount(m,c,wl,11,3,3);assert o['keys']==b['keys']==z['keys']and o['status']==b['status']==z['status']=='EXHAUSTIVE';assert (k in o['keys'])==(kind=='PLANT');rows.append(dict(machine=m,kind=kind,legal=o['legal'],domain=o['domain'],all_three_key_sets_agree=True,last_symbol_checked=True))
 write(R/'GEOMETRY_CONTROL.json',dict(rows=rows,all_agree=True,all9bodies=True,source_sha256=sha(Path(__file__))));clock('geometry_control_checkpoint',cases=len(rows))
if __name__=='__main__':stage('geometry_control',main)

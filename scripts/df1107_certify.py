"""Independent explicit Hall certificates for tierBdeaths; no new family calls."""
from df1107_sweep import *
def hall(dom,n=83):
 owner=[-1]*n
 def visit(g,seen):
  bits=dom[g]
  while bits:
   bit=bits&-bits;bits-=bit;s=bit.bit_length()-1
   if seen[s]:continue
   seen[s]=True
   if owner[s]<0 or visit(owner[s],seen):owner[s]=g;return True
  return False
 for g in sorted(range(n),key=lambda g:dom[g].bit_count()):
  seen=[False]*n
  if not visit(g,seen):
   sites=[s for s in range(n)if seen[s]];glyphs=sorted({g}|{owner[s]for s in sites if owner[s]>=0});union=0
   for h in glyphs:union|=dom[h]
   assert union==sum(1<<s for s in sites);assert len(glyphs)>len(sites)
   return dict(glyphs=glyphs,site_union=str(union),glyph_count=len(glyphs),site_count=len(sites),deficiency=len(glyphs)-len(sites))
 return None

def main():
 clock('stage3_explicit_certificates_before');packet=read(G/'Eye.json')['ciphertext'];rows=load_csv(G/'Eye.csv');selected=[r for r in rows if r['arm']=='U'and r['tier']in[3,4]]
 tables={k:path_tables(k,max(L))for k in range(1,42)};depths=[set()for _ in range(83)]
 for row in packet:
  for t,g in enumerate(row):depths[g].add(t)
 proofs=[];residual=[];native=Native()
 for ix,r in enumerate(selected):
  bank=[(r['m']*a+r['s'])%83 for a in range(27)];tab=tables[r['k']];B=[]
  for t in range(max(L)):
   v=0
   for x in bank:v|=tab[t][x]
   B.append(v)
  dom=[]
  for ds in depths:
   v=(1<<83)-1
   for t in ds:v&=B[t]
   dom.append(v)
  h=hall(dom)
  if h:proofs.append(dict(id=r['id'],m=r['m'],s=r['s'],k=r['k'],certificate=h,kind='UNARY_HALL',covers_both_arms_and_all_fixed_maps=True))
  else:
   z=Domains(member(r['m'],r['s'],r['k'],'U'),packet).solve();assert z['status']=='EMPTY';residual.append(dict(member=r,independent=z,unary_Hall_open=True))
  if(ix+1)%10000==0:clock('stage3_explicit_certificates_progress',completed=ix+1)
 write(G/'tierB_Hall_certificates.json',proofs);write(G/'tierB_remaining.json',residual)
 write(R/'EXPLICIT_CERTIFICATES1107.json',dict(status='PASS',tierB_geometries=len(selected),independent_unary_Hall_certificates=len(proofs),independent_full_domain_residuals=len(residual),each_covers_both_arms=True,proofs=pin(G/'tierB_Hall_certificates.json'),residuals=pin(G/'tierB_remaining.json'),method='EveryHallcertificate explicitly lists a glyph subset and its union of necessaryunaryinitialsites, with fewer sites than glyphs. Eachdomain recomputed with independent literal right-action paths, not nativeproduction code. Any residual uses independent fullfixedpoint; all already excluded by frozen tierB. No new geometry, fit, score, or rawEyeaccess.'))
 clock('stage3_explicit_certificates_complete',Hall=len(proofs),residuals=len(residual));checkpoint('independent explicit certificates for every tier B geometry')
if __name__=='__main__':main()

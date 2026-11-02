"""Bounded construction study using exposed R0 sources only, no new pilot plants."""
from common916 import *
def pattern(x):
 d={};return tuple(d.setdefault(v,len(d)) for v in x)
def isomorphs(cipher,F):return [pattern(cipher[h['i']][h['start']:h['end']])==pattern(cipher[h['j']][h['other_start']:h['other_end']]) for h in F['passages']]
if __name__=='__main__':
 clock('stage2_geometry_build_before');tic=time.monotonic();F=read(D/'FORM.json');rows=[]
 for i in range(2):
  pt=read(G/'answers'/('r0_'+str(i)+'.json'))['source']['pt'];hist=collections.Counter();found=[]
  for j in range(256):
   k=KEY.build_key(916200000000+i*10000+j);cs=[ENC.encode(k,b) for b in pt];z=sum(isomorphs(cs,F));hist[z]+=1
   if z==18:found.append(j)
  rows.append(dict(id='r0_'+str(i),keys=256,histogram=dict(hist),full18=len(found),first_full=found[0] if found else None))
 charge('geometry_construction_512keys',time.monotonic()-tic);write(D/'GEOMETRY_BUILD.json',dict(rows=rows));clock('stage2_geometry_build_complete',rows=rows)

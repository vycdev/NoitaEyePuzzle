from common916 import *
from geometry916 import isomorphs
clock('stage2_geometry_key_resampling_before');tic=time.monotonic();F=read(D/'FORM.json');rows=[]
for i in range(2):
 pt=read(G/'answers'/('r0_'+str(i)+'.json'))['source']['pt'];hist=collections.Counter();found=[]
 for j in range(8192):
  k=KEY.build_key(916210000000+i*100000+j);cs=[ENC.encode(k,b) for b in pt];z=sum(isomorphs(cs,F));hist[z]+=1
  if z==18:
   found.append(j);write(G/('geometry_full18_'+str(i)+'.json'),dict(key=k,cipher=cs,index=i));break
  if j%1024==1023:clock('geometry_resampling_progress',index=i,keys=j+1,best=max(hist))
 rows.append(dict(id='r0_'+str(i),keys=j+1,histogram=dict(hist),full18=len(found),first_full=found[0] if found else None))
charge('geometry_key_resampling',time.monotonic()-tic);write(D/'GEOMETRY_RESAMPLING.json',dict(rows=rows));clock('stage2_geometry_key_resampling_complete',rows=rows)

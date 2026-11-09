"""Independent source/prefix/geometry replay of the sealed400-draw admission panel."""
from rc1214_stage2 import source_setup,sourcebook
import rc1214_model as m
from rc1214_common import *

def prefix(k,s,pt):
 out=[]
 for b,row in enumerate(pt):
  rr=[]
  for t,a in enumerate(row[:49]):
   prev=pt[b][t-1]if t else pt[b-1][-1]if b else None
   h=(t+(k['tau'][prev]if prev is not None else 0))%k['period']+k['period']*k['rank'];z=(k['multiplier']*pow(a+1,k['power'],83)+k['shift']+7*h+5)%83;divisor=1+h%6
   rank=sum((y.bit_count()%divisor,y)<(z.bit_count()%divisor,z)for y in range(83));rr.append(s[rank])
  out.append(rr)
 return out

def replay():
 clock('independent_admission_replay_before');source_setup();geo=read(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json');names=geo['names'];forks={(names.index(x['a']),names.index(x['b'])):x['length']for x in geo['pairwise_common_prefix']};cells=[]
 for t in range(49):
  parent=list(range(9))
  def root(a):
   while parent[a]!=a:a=parent[a]
   return a
  def join(a,b):parent[root(b)]=root(a)
  for(a,b),f in forks.items():
   if t<f:join(a,b)
  if geo['mask49'][t]:join(0,1)
  cells.extend((a,b,t,t-f)for(a,b),f in forks.items()if t>f and root(a)!=root(b))
 rows=[];physical=0;feature_count=0
 for li,lang in enumerate(('EN','FI')):
  sealed=read(G/f'outputs/joint_{lang}.json');features=[];masks=[]
  for i in range(200):
   seed=1214110000+1000*li+i;pt,_=m.source_packet(lang,seed,book=sourcebook(lang,'panel'));c=m.cfg('BODY_SCALE');k,s=draw(c,seed^0x12140000);ct=prefix(k,s,pt)
   assert ct==[r[:49]for r in m.encode(c,k,s,pt)];physical+=9*49
   values=[0]*12
   for a,b,t,d in cells:
    if ct[a][t]!=ct[b][t]:continue
    values[0]+=1;ib=next(j for j,v in enumerate((4,8,16,24,36,48))if d<=v);values[1+ib]+=1;values[7 if names[a].startswith('east')==names[b].startswith('east')else 8]+=1;values[9 if b<3 else 10 if a>=3 else 11]+=1
   mask=[a==b for a,b in zip(ct[0],ct[1])]==MASK;assert values==sealed['features'][i]and mask==sealed['mask'][i];features.append(values);masks.append(mask);feature_count+=12
  bands=[[sorted(r[j]for r in features)[4],sorted(r[j]for r in features)[194]]for j in range(12)];old=read(R/'ADMISSION1214.json')['rows'][0]['joint'][lang];assert bands==old['bands'];rows.append(dict(language=lang,draws=200,mask=sum(masks),late_band=bands[6],all12bands_exact=True))
 write(R/'INDEPENDENT_ADMISSION_REPLAY1214.json',dict(status='PASS',rows=rows,scalar_prefix_cells=physical,feature_values=feature_count,independent_rank_counting=True,independent_union_find_geometry=True,independent_sorted_order_statistic_bands=True,original_outputs_unchanged=True,no_new_fresh_claim=True,Eye_contact=False));clock('independent_admission_replay_complete',cells=physical)
if __name__=='__main__':replay()

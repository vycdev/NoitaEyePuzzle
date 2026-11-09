"""Independent order-statistic recount and scalar/vector profile agreement."""
from m107_1211_common import *
def main():
 a=read(R/'ADMISSION1211.json');target=[50,3,8,12,16,9,2,28,22,4,29,17];n=0;cols=0
 for row in a['rows']:
  for lang,r in row['languages'].items():
   p=ROOT/r['bulk']['path'];assert pin(p)==r['bulk'];d=read(p);vv=d['features'];lo=[sorted(v[j]for v in vv)[4]for j in range(12)];hi=[sorted(v[j]for v in vv)[194]for j in range(12)];compatible=all(l<=t<=h for l,t,h in zip(lo,target,hi));joint=sum(m and all(l<=x<=h for l,x,h in zip(lo,v,hi))for m,v in zip(d['mask'],vv))if compatible else 0
   assert joint==r['joint_pass']and sum(d['mask'])==r['mask_pass']and compatible==r['target_compatible'];assert list(map(list,zip(lo,hi)))==r['bands'];n+=len(vv)
 for r in a['column_rows']:
  if r['status']!='COMPLETE':continue
  p=ROOT/r['bulk']['path'];assert pin(p)==r['bulk'];d=read(p)
  for name,v in [('T0',d['T0']),*d['designs'].items()]:
   v=sorted(v);s=r['T0']if name=='T0'else r['designs'][name];assert(v[1],v[197],(v[99]+v[100])/2,v[1]<=50<=v[197])==(s['q01'],s['q99'],s['median'],s['contains50']);cols+=1
 from m107_1211_admission_lib import feats
 from m107_1211_stat import statistic
 profiles=0
 for p in sorted(R.glob('SEAL_*.json')):
  s=read(p);d=read(ROOT/s['input']['path']);ct=d['ct']
  if len(ct)!=9 or min(map(len,ct))<49:continue
  t=statistic(ct);scalar=[t['K'],*t['Kd'],t['side']['same'][0],t['side']['cross'][0],*[t['subtree'][k][0]for k in('A_A','B_B','A_B')]];assert scalar==feats(ct);profiles+=1
 dump('INDEPENDENT_RECOUNT1211',dict(utc=utc(),status='PASS',joint_rows=n,column_band_checks=cols,scalar_vector_profiles=profiles,method='Sorted fifth/195th and second/198th order statistics plus direct medians; no numpy quantile call. Independent graph-reachability scalar feature definition versus vectorized indices. No new source draw, selection, gate or Eye call.'))
if __name__=='__main__':main()

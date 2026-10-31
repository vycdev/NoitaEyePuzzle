"""Saved-only descriptive reconstruction; never an input to main decisions."""
from base775 import *
sys.path.append(str(P772))
def recount():
 native();import reduce772 as V
 out={};total=0;bad=[];scope=collections.Counter()
 for stage in ['pilot','main']:
  rs=list(rows(P772/'generated'/stage/'rows.jsonl'))
  for a in sorted({r['id']for r in rs}):
   vv=[V.augment(r)for r in rs if r['id']==a]
   for r in vv:r['CMm']=r['MF']and all(v for k,v in r['gates'].items()if k not in FLOORS)
   out[stage+'/'+a]=dict(n=len(vv),CMm=sum(r['CMm']for r in vv),CMm5=sum(r['CMm5']for r in vv),RUN5=sum(r['RUN5']for r in vv),M_ge12=sum(r['merged_windows']>=12 for r in vv),n5_ge12=sum(r['n5']>=12 for r in vv),largest_le5=sum(r['largest']<=5 for r in vv),bins=[statistics.median(r['bins'][k]for r in vv)for k in range(5)],largest_quantiles=np.quantile([r['largest']for r in vv],[.01,.05,.5,.95,.99]).tolist())
  for s in rows(P772/'generated'/stage/'sources.jsonl'):
   total+=1;scope[s['source_tag']]+=1;b=global_no24(s['pt'])
   if b:bad.append(dict(stage=stage,trial=s['trial'],source_tag=s['source_tag'],source_hash=s['source_hash'],runs=b))
 save('OWNER_COUNTS_RECOUNT.json',dict(rows=out,source_count=total,global_failures=bad,global_failure_count=len(bad),source_scope=dict(scope)))
 checkpoint('stage0_saved_recount',source_count=total,global_failures=len(bad));return dict(global_failures=len(bad))
def roots():
 native();want=['R63_B3','K0_B3','R63_W2','K0_W1'];counts=collections.Counter();details=[]
 for q in rows(P772/'generated/main/packets.jsonl'):
  a=q['id']
  if a not in want or counts[a]>=256:continue
  _,hs,n=R.detect(q['S']);u=R.UF()
  for h in hs[:n]:
   for k in range(h.n):u.union(OFF[h.i]+h.s+k,OFF[h.j]+h.u+k)
  group=max(u.components(),key=lambda g:(len(g),[-x for x in g]));g=set(group)
  positions={str(i):[p-o for p in group if o<=p<o+L[i]]for i,o in enumerate(OFF)}
  joined=[]
  for h in hs[:n]:
   if any(OFF[h.i]+h.s+k in g for k in range(h.n)):joined.append([h.i,h.j,h.d,h.s,h.t])
  minus1=[v for v in joined if v[:3]==[7,8,-1]];minus2=[v for v in joined if v[:3]==[7,8,-2]]
  overlap=any(max(x[3],y[3])<min(x[4],y[4])for x in minus1 for y in minus2)
  details.append(dict(id=a,trial=q['trial'],largest=len(group),positions=positions,W4_64_65=all(OFF[7]+t in g for t in [64,65]),overlap=overlap,joining_windows=joined));counts[a]+=1
  if all(counts[x]==256 for x in want):break
 save('GIANT_BLOCKS.json',details,G);out={}
 for a in want:
  vv=[v for v in details if v['id']==a];large=[v for v in vv if v['largest']>5]
  out[a]=dict(n=len(vv),W4_64_65=sum(v['W4_64_65']for v in vv),above5=len(large),overlap_in_above5=sum(v['overlap']for v in large),body_clock_counts={str(i):dict(collections.Counter(t for v in large for t in v['positions'][str(i)]))for i in range(9)},largest=describe([v['largest']for v in vv]))
 share=out['R63_B3']['W4_64_65']/256;label='ROOT_CONFIRMED'if share>=.9 else'ROOT_PARTIAL'if share>=.5 else'ROOT_NOT'
 save('GIANT_ROOTS.json',dict(label=label,cells=out,detail_path='generated/GIANT_BLOCKS.json',detail_hash=digest(details)));checkpoint('stage1_roots',label=label,counts=dict(counts));return dict(label=label)

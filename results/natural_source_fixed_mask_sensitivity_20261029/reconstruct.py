"""Separate record/table implementation; streaming counter, no old aggregates."""
import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[n]='1'
import collections, json, pathlib, sys
sys.dont_write_bytecode=True
import instruments as I
def read(p):return [json.loads(s) for s in pathlib.Path(p).read_text().splitlines()]
def dump(p,z):p.write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
packets,pairs,dest=sys.argv[1:];out=pathlib.Path(dest);out.mkdir(parents=True,exist_ok=True);qs=read(packets);rs=read(pairs);lookup={(q['cell'],q['id'],q['trial']):q for q in qs}
bins=collections.defaultdict(list)
for r in rs:
 q=lookup[r['cell'],r['arm'],r['trial']];x=I.streaming(q['S'][r['i']],q['S'][r['j']]);p=I.streaming(q['pt'][r['i']],q['pt'][r['j']]);expected=dict(cell=r['cell'],trial=r['trial'],arm=r['arm'],language=r['language'],i=r['i'],j=r['j'],eligible=x is not None,plaintext_returns=p['returns'],plaintext_opportunities=p['opportunities'],plaintext_Lmax=p['Lmax'],**(x or {}));assert expected==r
 for lang in ('all',r['language']):bins[r['cell'],r['arm'],lang].append(r)
result={f'L{L}Q{Q}':{a:{} for a in ('TB3','FA16','SR12')} for L in (8,24,48) for Q in (0,1,2)}
for (cell,arm,lang),rr in bins.items():
 ids=sorted({r['trial'] for r in rr});g=[{t:[r for r in rr if r['trial']==t]} for t in ids];hist=collections.Counter();runset=set();maskset=set();eg=set();mg=set();dg=set();dmask=set();N4=N8=returns=numer=ep=mp=dp=hits=dhits=pr=po=0
 for r in rr:
  t=r['trial'];ep+=r['eligible'];mp+=r.get('mask_eligible',False);dp+=r.get('d24_eligible',False);hits+=r.get('mask',False);dhits+=r.get('strict24',False)
  if r['eligible']:eg.add(t)
  if r.get('mask_eligible'):mg.add(t)
  if r.get('d24_eligible'):dg.add(t)
  if r.get('strict24'):dmask.add(t)
  if r.get('mask'):maskset.add(t)
  for lag,n in r.get('runs',[]):
   hist[n]+=1;N4+=n>=4;N8+=n>=8;returns+=n;numer+=n if n>=2 else 0
   if n>=13:runset.add(t)
  pr+=r.get('plaintext_returns',0);po+=r.get('plaintext_opportunities',0)
 n=len(ids);result[cell][arm][lang]=dict(groups=n,run_groups=len(runset),run_ci=I.cp(len(runset),n),mask_groups=len(maskset),mask_ci=I.cp(len(maskset),n),eligible_groups=len(eg),mask_eligible_groups=len(mg),d24_eligible_groups=len(dg),eligible_pairs=ep,mask_eligible_pairs=mp,d24_eligible_pairs=dp,mask_pairs=hits,d24_mask_pairs=dhits,d24_mask_groups=len(dmask),hist=dict(sorted(hist.items())),max=max(hist,default=0),N4=N4,N8=N8,returns=returns,RF_numerator=numer,RF=numer/returns if returns else None,plaintext_returns=pr,plaintext_opportunities=po)
dump(out/'AGGREGATE.json',result);dump(out/'RECONSTRUCTION.json',dict(status='PASS',packets=len(qs),pairs=len(rs),cells=len(result)))

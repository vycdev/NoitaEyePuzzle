from law885 import *
clock('law_arithmetic_before');tic=time.monotonic();tab=read(D/'YIELD.json')['pooled_table'];out={}
for ord,spec in enumerate(SETTINGS):
 rows=[]
 for i in range(128):
  s=source(spec,885300000+ord*1000000+i*1000,i);z,runs=depths(s['pt']);mask=[{t for p in s['placements']if p['body']==b for t in range(p['start'],p['start']+len(p['text']))}for b in range(9)];a=np.zeros((5,5),dtype=np.int64)
  for b,c,t,bi,d in slots(s['pt']):
   fb=t>OPEN[b]and t not in mask[b];fc=t>OPEN[c]and t not in mask[c];a[bi]+=[int(fb)+int(fc),int(fb and fc),int(fb and fc and t<=OPEN[b]+spec['W']and t<=OPEN[c]+spec['W']),int(d>=4),1]
  rows.append(dict(depth=z,runs=runs,filler=a.tolist(),ties=CT.tie_bins(s['pt']),attempts=s['attempts'],R=maprow(s)['R']))
 forecast={m:dict(S2=statistics.median(sum(sum(r['depth'][b][d]*tab[m][b][d]['rate']for d in range(6))for b in range(4))for r in rows),bins=[statistics.median(sum(r['depth'][b][d]*tab[m][b][d]['rate']for d in range(6))for r in rows)for b in range(5)])for m in tab}
 a=np.sum([r['filler']for r in rows],axis=0);out[spec['id']]=dict(n=128,mean_literal_ties=[statistics.mean(r['ties'][b]for r in rows)for b in range(5)],filler_share=[float(x[0]/(2*x[4]))for x in a],both_filler_share=[float(x[1]/x[4])for x in a],both_strip_filler_share=[float(x[2]/x[4])for x in a],letters_depth4plus=[float(x[3]/128)for x in a],depth_hist=np.sum([r['depth']for r in rows],axis=0).tolist(),run_hist=dict(sum((collections.Counter(r['runs'])for r in rows),collections.Counter())),forecast=forecast,median_R=statistics.median(r['R']for r in rows))
 write(G/(spec['id']+'_arithmetic.json'),rows)
 print(spec['id'],canon(forecast),flush=True)
write(D/'ARITHMETIC.json',out);checkpoint('law_arithmetic_complete',seconds=time.monotonic()-tic)

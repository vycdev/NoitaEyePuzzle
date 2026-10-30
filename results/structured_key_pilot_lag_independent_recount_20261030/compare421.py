#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import csv,json,statistics,hashlib,pathlib,sys,time
import recount421 as r
D=r.D;G=r.G;SRC=r.SRC
FIELDS=['hits','opp','S2','E8','bins_hits','bins_opp']
def run(out):
 out.mkdir(parents=True,exist_ok=True)
 pins=json.loads((D/'INPUT_FREEZE.json').read_text())['pins']
 for n in ['PILOT_CASES.csv','PILOT.json','generated/pilot_scores.jsonl']:
  assert r.sha(SRC/n)==pins[n]['sha256'] and (SRC/n).stat().st_size==pins[n]['bytes']
 raw=[json.loads(x) for x in (G/'input_export.jsonl').open()];r.validate_records(raw)
 own=[r.measure(x) for x in raw]; assert own==[r.measure(x,r.pair_vector) for x in raw]
 serial=''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in own)
 assert hashlib.sha256(serial.encode()).hexdigest()==json.loads((D/'MEASUREMENT_SEAL.json').read_text())['measurements_sha256']
 key=r.keyed(own); summary,prose=r.report(own);r.dump(out/'summary.json',summary);(out/'prose.txt').write_text(prose)
 scores=[json.loads(x) for x in (SRC/'generated/pilot_scores.jsonl').open()]
 rows=list(csv.DictReader((SRC/'PILOT_CASES.csv').open())); product=json.loads((SRC/'PILOT.json').read_text())
 for source in (scores,rows):
  ks=[(x['id'],int(x['trial'])) for x in source];assert len(ks)==len(set(ks))==112 and set(ks)==set(key)
 discrepancies=[]; counts={}; maxima={};unavailable={}
 for name,source in [('scores',scores),('csv',rows)]:
  counts[name]=0;unavailable[name]=set()
  for x in source:
   t=int(x['trial']);a=x['id']; ours=key[a,t];assert x['language']==ours['language']
   if name=='scores': other={'hits':x['lag_counts'],'opp':x['opportunities'],'S2':x['S2'],'E8':x['E8'],'bins_hits':x['counts'],'bins_opp':x['bin_opportunities']}
   else:other={'S2':int(x['S2']),'E8':float(x['E8']) if x['E8'] not in ('','None','null') else None,'bins_hits':json.loads(x['counts'])}
   c=r.compare_fields(ours,other,FIELDS);counts[name]+=c['compared'];unavailable[name].update(c['unavailable'])
   for f,b in other.items():
    aa=ours[f] if isinstance(ours[f],list) else [ours[f]];bb=b if isinstance(b,list) else [b]
    for v,w in zip(aa,bb):
     if v is not None and w is not None:maxima[f]=max(maxima.get(f,0),abs(v-w))
   for diff in c['discrepancies']:
    d={'product':name,'id':a,'trial':t,**diff}; f=diff['field'];v=diff.get('ours');w=diff.get('theirs')
    if isinstance(v,(int,float)) and isinstance(w,(int,float)): maxima[f]=max(maxima.get(f,0),abs(v-w))
    if f in ('hits','opp') and 'index' in diff:
     lag=diff['index'];p=next((p for p in ours['pairs'] if p['hits' if f=='hits' else 'opp'][lag]),None)
     d['own_contributing_pair']=[p['i'],p['j']] if p else None;d['lag']=lag+1
    discrepancies.append(d)
 # Compare the producer's per-arm S2/E8 medians, missing and lag window medians/totals.
 for a in r.ARMS:
  for suffix,slot in [('', 'original'),('_NULL','null')]:
   k=a+suffix;cell=product['cells'][k];os=summary['arms'][a][slot];rs=[key[k,t] for t in r.TRIALS]
   ours={'S2_median':os['median_S2'],'E8_median':os['median_E8'],'E8_missing':os['missing_E8'],'bins_medians':[statistics.median([z['bins_hits'][i] for z in rs]) for i in range(5)],'bins_pooled':os['hits']}
   theirs={'S2_median':cell['S2']['median'],'E8_median':cell['E8']['median'],'E8_missing':cell['E8']['missing'],'bins_medians':cell['lag_profile_medians'],'bins_pooled':cell['lag_profile_pooled']}
   c=r.compare_fields(ours,theirs,list(ours));counts.setdefault('pilot_aggregates',0);counts['pilot_aggregates']+=c['compared']
   for f,b in theirs.items():
    aa=ours[f] if isinstance(ours[f],list) else [ours[f]];bb=b if isinstance(b,list) else [b]
    for v,w in zip(aa,bb):
     if v is not None and w is not None:maxima[f]=max(maxima.get(f,0),abs(v-w))
   for diff in c['discrepancies']:
    d={'product':'PILOT.json','id':k,**diff};v=diff.get('ours');w=diff.get('theirs');f=diff['field']
    if isinstance(v,(int,float)) and isinstance(w,(int,float)):maxima[f]=max(maxima.get(f,0),abs(v-w))
    discrepancies.append(d)
 status={'records':112,'compared_cells':counts,'unavailable':{k:sorted(v) for k,v in unavailable.items()},'discrepancy_count':len(discrepancies),'by_product':{n:sum(x['product']==n for x in discrepancies) for n in ('scores','csv','PILOT.json')},'by_field':{n:sum(x['field']==n for x in discrepancies) for n in sorted(set(x['field'] for x in discrepancies))},'maximum_absolute_difference':maxima,'first_discrepancy':discrepancies[0] if discrepancies else None,'status':'DISCREPANCY' if discrepancies else 'AGREE_ON_AVAILABLE','grade':'FAILED_CONTROL unchanged'}
 r.dump(out/'comparison.json',{'status':status,'discrepancies':discrepancies});r.dump(out/'status.json',status)
 lines=['| Arm | Original median S2 / E8 | Null median S2 / E8 | Original pooled / ratio of medians | Null pooled / ratio of medians |','|---|---:|---:|---:|---:|']
 def fmt(v): return 'undefined' if v is None else f'{v:.6f}'
 for a in r.ARMS:
  x=summary['arms'][a];o=x['original'];n=x['null']
  lines.append(f"| {a} | {o['median_S2']} / {fmt(o['median_E8'])} | {n['median_S2']} / {fmt(n['median_E8'])} | {fmt(o['pooled_ratio'])} / {fmt(o['ratio_of_medians'])} | {fmt(n['pooled_ratio'])} / {fmt(n['ratio_of_medians'])} |")
 lines+=['','Paired original minus own null: mean difference [conditional 95% percentile interval], valid/missing.','', '| Arm | Early 1–8 | Late 9–32 | S2 | E8 |','|---|---:|---:|---:|---:|']
 for a in r.ARMS:
  vals=[]
  for f in ('early','late','S2','E8'):
   z=summary['arms'][a]['paired'][f];ci=z['percentile95'];vals.append(f"{fmt(z['mean'])} [{fmt(ci[0])}, {fmt(ci[1])}] {z['n_valid']}/{z['missing']}" if ci else f"undefined {z['n_valid']}/{z['missing']}")
  lines.append('| '+a+' | '+' | '.join(vals)+' |')
 lines+=['','Pooled hits/opportunities by window: 1–4, 5–8, 9–16, 17–32, 33–64.','','| Arm | Original | Own null |','|---|---|---|']
 for a in r.ARMS:
  x=summary['arms'][a]
  def windows(z):return ', '.join(f'{h}/{o}' for h,o in zip(z['hits'],z['opp']))
  lines.append(f"| {a} | {windows(x['original'])} | {windows(x['null'])} |")
 (out/'tables.md').write_text('\n'.join(lines)+'\n')
 return status
if __name__=='__main__':
 start=time.monotonic();path=G/sys.argv[1];print(json.dumps(run(path),indent=2));print('elapsed',time.monotonic()-start)

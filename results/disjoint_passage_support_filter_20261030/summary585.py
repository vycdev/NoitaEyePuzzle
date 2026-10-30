import json,pathlib,statistics,random,collections,itertools,datetime,hashlib
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; F='F_DISJOINT'
def read(p):return json.loads(p.read_text())
def write(n,v):(D/n).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
# Independently enumerate each incidence directly from raw H and test interval overlaps without shared helpers.
def slow(H):
 incidence={}
 for h in H:
  i,j=h['i'],h['j'];s,t=h['start'],h['other_start'];l=h['length']
  w=(i,j,s,t,l) if i<j else (j,i,t,s,l)
  for x,y in h['arrows']:
   e=(min(x,y),max(x,y));incidence.setdefault(e,set()).add(w)
 out={}
 for e,ws in incidence.items():
  dis=False;multi=False
  for a,b in itertools.combinations(ws,2):
   multi |= a[:2]!=b[:2]
   aa={a[0]:(a[2],a[2]+a[4]),a[1]:(a[3],a[3]+a[4])};bb={b[0]:(b[2],b[2]+b[4]),b[1]:(b[3],b[3]+b[4])}
   conflict=False
   for body in aa:
    if body in bb and max(aa[body][0],bb[body][0])<min(aa[body][1],bb[body][1]):conflict=True
   if not conflict:dis=True
  out[e]=(len(ws)>=2,dis,multi,sorted(ws))
 return out
def check(stage):
 qs=[json.loads(s) for s in (G/stage/'packets.jsonl').read_text().splitlines()];provs=read(G/stage/'provenance.json')
 count=0
 for q,p in zip(qs,provs):
  oracle=slow(q['H']);assert len(oracle)==len(p['edges'])
  for item in p['edges']:
   z=oracle[tuple(item['edge'])]; assert z[3]==[tuple(w) for w in item['windows']]
   assert [x in item['retained'] for x in ('B','F_DISJOINT','F_MULTIPAIR')]==list(z[:3]);count+=1
 return {'carriers':len(qs),'edges':count}
checks={s:check(s) for s in ('pilot','main')};write('SUPPORT_AUDIT.json',{'status':'PASS','implementation':'literal independent interval intersection and per-edge incidence; every carrier','checks':checks})
rows=read(D/'MAIN_ROWS.json');provs=read(G/'main'/'provenance.json');rng=random.Random(58520261030)
def ci(values):
 vals=[]
 for _ in range(10000): vals.append(statistics.mean(values[rng.randrange(len(values))] for _ in values))
 vals.sort();return [vals[249],vals[9749]]
def ratio(r,f,k):return r[f][k]/r['A'][k] if r['A'][k] else None
summ={}
for arm in ('DICE24','K0'):
 rs=[r for r in rows if r['id']==arm];z={}
 for f in ('A','B',F):
  z[f]={'component_values':[r[f]['component'] for r in rs],'component_median':statistics.median(r[f]['component'] for r in rs),'component_range':[min(r[f]['component'] for r in rs),max(r[f]['component'] for r in rs)],'edges':sum(r[f]['edges'] for r in rs),'guaranteed':sum(r[f]['guaranteed'] for r in rs),'cross':sum(r[f]['cross'] for r in rs),'local_equal':sum(r[f]['local_equal'] for r in rs)}
  for k in ('guaranteed','cross'):z[f][k+'_retention']=sum(r[f][k] for r in rs)/sum(r['A'][k] for r in rs) if sum(r['A'][k] for r in rs) else None
 z['splits']={}
 for group in ('language','book'):
  z['splits'][group]={}
  for v in sorted({str(r[group]) for r in rs}):
   subset=[r for r in rs if str(r[group])==v];z['splits'][group][v]={'n':len(subset),'component_medians':{f:statistics.median(r[f]['component'] for r in subset) for f in ('A','B',F)}}
 summ[arm]=z
pairs=list(zip(rows[::2],rows[1::2]));dif=[b[F]['component']-a[F]['component'] for a,b in pairs]
gdiff=[ratio(b,F,'guaranteed')-ratio(a,F,'guaranteed') for a,b in pairs if ratio(a,F,'guaranteed') is not None and ratio(b,F,'guaranteed') is not None]
drs=rows[::2];cg=[ratio(r,F,'cross') for r in drs if ratio(r,F,'cross') is not None];gg=[ratio(r,F,'guaranteed') for r in drs if ratio(r,F,'guaranteed') is not None]
# Whole group bootstrap for mean per-group retention contrasts F-A (paired).
bootstrap={'component_K0_minus_DICE_mean':{'mean':statistics.mean(dif),'ci95':ci(dif),'n':len(dif)},'guaranteed_retention_K0_minus_DICE_mean':{'mean':statistics.mean(gdiff),'ci95':ci(gdiff),'n':len(gdiff)},'DICE_cross_F_minus_A':{'mean':statistics.mean(x-1 for x in cg),'ci95':ci([x-1 for x in cg]),'n':len(cg)},'DICE_guaranteed_F_minus_A':{'mean':statistics.mean(x-1 for x in gg),'ci95':ci([x-1 for x in gg]),'n':len(gg)},'resamples':10000,'seed':58520261030,'unit':'paired whole source group, percentile 95%'}
anatomy={}
for arm in ('DICE24','K0'):
 c=collections.Counter()
 for r,p in zip(rows,provs):
  if r['id']!=arm:continue
  for e in p['edges']:
   c['all']+=1;c['cross']+=e['cross'];c['guaranteed']+=e['guaranteed'];c['local_equal']+=e['local_equal']; c['multiwindow']+=len(e['windows'])>=2;c['multipair']+=len({tuple(w[:2]) for w in e['windows']})>=2
   if F in e['retained']:
    c['F']+=1;c['F_cross']+=e['cross'];c['F_guaranteed']+=e['guaranteed'];c['F_local_equal']+=e['local_equal'];c['F_multipair']+=len({tuple(w[:2]) for w in e['windows']})>=2
 anatomy[arm]=dict(c)
result=read(D/'MAIN_RESULT.json');result['status']='FILTER_SEPARATES' if result['rank']['p']<=.01 else 'FILTER_NOT_CONFIRMED';write('SUMMARY.json',{'main_verdict':result,'arms':summ,'bootstrap':bootstrap,'anatomy':anatomy});write('MAIN_RESULT.json',result)
with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'summary_independent_support_checkpoint','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')

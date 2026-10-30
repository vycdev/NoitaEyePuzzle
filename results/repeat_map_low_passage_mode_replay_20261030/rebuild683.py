"""Separate full-table reconstruction from serialized compact rows."""
import json,math,collections,random,pathlib,sys,time
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3');BOOKS={'en':(1342,1400,5186),'fi':(7000,11940,13691,13920,36190,45046)}
def nr(values,p):
 if not values:return None
 return sorted(values)[max(0,math.ceil(len(values)*p)-1)]
def describe(items):
 p=collections.Counter();j=collections.Counter();ct=collections.Counter();groups={0:[],1:[]}
 for r in items:
  low=int(r['P']<=2); zero=int(r['J']==0);p[r['P']]+=1;j[r['J']]+=1;ct[low,zero]+=1;groups[low].append(r['J'])
 def qs(a):return {str(q):nr(a,q) for q in (.025,.25,.5,.75,.975)}
 return {'n':len(items),'L':ct[1,0]+ct[1,1],'Z':ct[0,1]+ct[1,1],'cross':{f'{a}{b}':ct[a,b] for a in (0,1) for b in (0,1)},'P_hist':dict(sorted(p.items())),'J_hist':dict(sorted(j.items())),'J_quantiles':qs([r['J'] for r in items]),'J_given_L':{str(l):{'n':len(groups[l]),'quantiles':qs(groups[l]),'cdf_counts':{str(v):sum(x<=v for x in groups[l]) for v in sorted(set(groups[l]))}} for l in (0,1)}}
def rebuild(rows,B=2000):
 by={}; strata=collections.defaultdict(list)
 for r in rows:
  assert r['id'] in ARMS and r['language'] in BOOKS and r['book'] in BOOKS[r['language']] and r['R']-r['J']==r['M'] and ((r['J']==0)==(r['R']==0))
  key=(r['trial'],r['id']);assert key not in by;by[key]=r
  for label in ('all',r['language'],f"{r['language']}/{r['book']}"):strata[r['id']+'/'+label].append(r)
 for (trial,arm),r in by.items():
  k=by[trial,'K0'];assert (r['source'],r['book'],r['language'])==(k['source'],k['book'],k['language'])
 result={'strata':{},'paired':{}}
 for arm in ARMS:
  for label in ['all']+list(BOOKS)+[f'{l}/{b}' for l in BOOKS for b in BOOKS[l]]:result['strata'][arm+'/'+label]=describe(strata[arm+'/'+label])
 for arm in ARMS[1:]:
  pairs=[(by[t,'K0'],by[t,arm]) for t,a in sorted(by) if a==arm];n=len(pairs)
  if not n:result['paired'][arm]={'n':0};continue
  ret={}
  for name in ('L','Z'):
   c=collections.Counter()
   for a,b in pairs:
    f=lambda r: r['P']<=2 if name=='L' else r['J']==0
    c[f(a),f(b)]+=1
   ret[name]={'gain':c[False,True],'loss':c[True,False],'both':c[True,True],'neither':c[False,False]}
  cells={f'{x}{y}':{'n':0,'sum_difference':0} for x in (0,1) for y in (0,1)}
  for a,b in pairs:
   cell=cells[f"{int(a['P']<=2)}{int(b['P']<=2)}"];cell['n']+=1;cell['sum_difference']+=a['J']-b['J']
  for v in cells.values():v['contribution']=v['sum_difference']/n
  mix={}
  for ix,name in ((0,'K0'),(1,arm)):
   rs=[p[ix] for p in pairs];d=describe(rs);mix[name]={'n':n,'weights_counts':[d['J_given_L'][str(i)]['n'] for i in (0,1)],'conditional':d['J_given_L'],'overall_cdf_counts':{str(v):sum(r['J']<=v for r in rs) for v in sorted({r['J'] for r in rs})},'overall_median':nr([r['J'] for r in rs],.5)}
  blocks=collections.defaultdict(list)
  for a,b in pairs:blocks[a['language'],a['book']].append((a,b))
  rng=random.Random(683000+ARMS.index(arm));dist=[[],[],[]]
  for _ in range(B):
   x=y=z=0
   for group in sorted(blocks):
    sample=blocks[group]
    for __ in range(len(sample)):
     a,b=sample[rng.randrange(len(sample))];x+=(b['P']<=2)-(a['P']<=2);y+=(b['J']==0)-(a['J']==0);z+=a['J']-b['J']
   for i,v in enumerate((x,y,z)):dist[i].append(v/n)
  ret.update(n=n,cells=cells,J_mean_loss=sum(a['J']-b['J'] for a,b in pairs)/n,mixture=mix,bootstrap_intervals={name:[nr(v,.025),nr(v,.975)] for name,v in zip(('L_difference','Z_difference','J_mean_loss'),dist)},bootstrap_replicates=B);result['paired'][arm]=ret
 return result
def render(o):
 lines=['# Low passage census','', '|Arm / stratum|n|L count/rate|Z count/rate|L0Z0|L0Z1|L1Z0|L1Z1|J median|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for name,s in o['strata'].items():
  n=s['n'];c=s['cross'];lines.append(f"|{name}|{n}|{s['L']}/{n} ({s['L']/n if n else 0:.6f})|{s['Z']}/{n} ({s['Z']/n if n else 0:.6f})|{c['00']}|{c['01']}|{c['10']}|{c['11']}|{s['J_quantiles']['0.5']}|")
 lines+=['','Paired K0 minus arm J; gain means arm becomes positive for the named event.','', '|Arm|n|L gain/loss/both/neither|Z gain/loss/both/neither|mean J loss [95% bootstrap]|K0 / arm J median|','|---|---:|---|---|---|---|']
 for a,p in o['paired'].items():
  if p['n']:
   fmt=lambda d:'/'.join(str(d[x]) for x in ('gain','loss','both','neither'))
   lines.append(f"|{a}|{p['n']}|{fmt(p['L'])}|{fmt(p['Z'])}|{p['J_mean_loss']:.6f} {p['bootstrap_intervals']['J_mean_loss']}|{p['mixture']['K0']['overall_median']} / {p['mixture'][a]['overall_median']}|")
 return '\n'.join(lines)+'\n'
if __name__=='__main__':
 rows=[json.loads(x) for x in open(sys.argv[1])];t=time.monotonic();o=rebuild(rows);d=pathlib.Path(sys.argv[2]);d.mkdir(parents=True,exist_ok=True);(d/'TABLES.json').write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');(d/'TABLES.md').write_text(render(o));print('rebuild_seconds',time.monotonic()-t,flush=True)

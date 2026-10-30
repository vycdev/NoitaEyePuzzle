"""Frozen descriptive consumer for compact independent positional-graph rows."""
import json,math,collections,random
ARMS=['K0','R_6_3','R_8_0','R_6_2','R_4_3']; BOOKS={'en':{1400,1342,5186},'fi':{7000,11940,13691,13920,36190,45046}}
def quant(a,p):
 a=sorted(a); return a[max(0,math.ceil(p*len(a))-1)] if a else None
def stats(rows):
 n=len(rows); c=collections.Counter((r['P']<=2,r['J']==0) for r in rows)
 return {'n':n,'L':sum(v for (l,z),v in c.items() if l),'Z':sum(v for (l,z),v in c.items() if z),'cross':{f'{int(l)}{int(z)}':c[l,z] for l in (False,True) for z in (False,True)},'P_hist':dict(sorted(collections.Counter(r['P'] for r in rows).items())),'J_hist':dict(sorted(collections.Counter(r['J'] for r in rows).items())),'J_quantiles':{str(p):quant([r['J'] for r in rows],p) for p in (.025,.25,.5,.75,.975)},'J_given_L':{str(l):{'n':len(a:=[r['J'] for r in rows if (r['P']<=2)==bool(l)]),'quantiles':{str(p):quant(a,p) for p in (.025,.25,.5,.75,.975)},'cdf_counts':{str(x):sum(v<=x for v in a) for x in sorted(set(a))}} for l in (0,1)}}
def validate(rows,expected=None):
 seen=set(); blocks={}
 for r in rows:
  assert r['id'] in ARMS and r['language'] in BOOKS and r['book'] in BOOKS[r['language']]; assert r['P']>=0 and r['J']>=0 and r['R']-r['J']==r['M']; assert (r['J']==0)==(r['R']==0)
  k=(r['trial'],r['id']); assert k not in seen;seen.add(k)
  b=blocks.setdefault(r['trial'],{});b[r['id']]=r
 for t,b in blocks.items():
  assert 'K0' in b
  base=b['K0']; assert all((r['language'],r['book'],r['source'])==(base['language'],base['book'],base['source']) for r in b.values())
 if expected:
  assert collections.Counter(r['id'] for r in rows)==collections.Counter(expected)
 return blocks
def consume(rows,bootstrap=2000):
 blocks=validate(rows); out={'strata':{},'paired':{}}
 for arm in ARMS:
  subset=[r for r in rows if r['id']==arm]
  for label,sub in [('all',subset)]+[(lang,[r for r in subset if r['language']==lang]) for lang in BOOKS]+[(f'{lang}/{book}',[r for r in subset if r['language']==lang and r['book']==book]) for lang,books in BOOKS.items() for book in sorted(books)]:out['strata'][arm+'/'+label]=stats(sub)
 for arm in ARMS[1:]:
  pairs=[(b['K0'],b[arm]) for t,b in sorted(blocks.items()) if arm in b]; n=len(pairs)
  if not n:out['paired'][arm]={'n':0};continue
  pair={}
  for field,fn in [('L',lambda r:r['P']<=2),('Z',lambda r:r['J']==0)]:
   c=collections.Counter((fn(a),fn(b)) for a,b in pairs);pair[field]={'gain':c[False,True],'loss':c[True,False],'both':c[True,True],'neither':c[False,False]}
  cells={}
  for x in (0,1):
   for y in (0,1):
    ps=[(a,b) for a,b in pairs if (a['P']<=2)==bool(x) and (b['P']<=2)==bool(y)]; s=sum(a['J']-b['J'] for a,b in ps);cells[f'{x}{y}']={'n':len(ps),'sum_difference':s,'contribution':s/n}
  total=sum(a['J']-b['J'] for a,b in pairs); assert sum(x['sum_difference'] for x in cells.values())==total
  mixture={}
  for ix,name in [(0,'K0'),(1,arm)]:
   rs=[p[ix] for p in pairs]; st=stats(rs); n0=st['J_given_L']['0']['n'];n1=n-n0
   values=sorted(set(r['J'] for r in rs)); exact={str(v):sum(r['J']<=v for r in rs) for v in values}
   for v in values:
    assert sum(sum(r['J']<=v for r in rs if (r['P']<=2)==bool(x)) for x in (0,1))==exact[str(v)]
   mixture[name]={'n':n,'weights_counts':[n0,n1],'conditional':st['J_given_L'],'overall_cdf_counts':exact,'overall_median':quant([r['J'] for r in rs],.5)}
  # Whole-block resampling, preserving observed language/book quotas; fixed seed per arm.
  groups=collections.defaultdict(list)
  for a,b in pairs:groups[a['language'],a['book']].append((a,b))
  rng=random.Random(683000+ARMS.index(arm)); dist={'L_difference':[],'Z_difference':[],'J_mean_loss':[]}
  for _ in range(bootstrap):
   ls=zs=js=0
   for key,ps in sorted(groups.items()):
    for _ in ps:
     a,b=ps[rng.randrange(len(ps))];ls+=(b['P']<=2)-(a['P']<=2);zs+=(b['J']==0)-(a['J']==0);js+=a['J']-b['J']
   for k,v in [('L_difference',ls),('Z_difference',zs),('J_mean_loss',js)]:dist[k].append(v/n)
  pair.update(n=n,cells=cells,J_mean_loss=total/n,mixture=mixture,bootstrap_intervals={k:[quant(v,.025),quant(v,.975)] for k,v in dist.items()},bootstrap_replicates=bootstrap);out['paired'][arm]=pair
 return out
def markdown(out):
 lines=['# Low passage census','', '|Arm / stratum|n|L count/rate|Z count/rate|L0Z0|L0Z1|L1Z0|L1Z1|J median|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for k,s in out['strata'].items():
  n=s['n']; c=s['cross'];lines.append(f"|{k}|{n}|{s['L']}/{n} ({s['L']/n if n else 0:.6f})|{s['Z']}/{n} ({s['Z']/n if n else 0:.6f})|{c['00']}|{c['01']}|{c['10']}|{c['11']}|{s['J_quantiles']['0.5']}|")
 lines+=['','Paired K0 minus arm J; gain means arm becomes positive for the named event.','', '|Arm|n|L gain/loss/both/neither|Z gain/loss/both/neither|mean J loss [95% bootstrap]|K0 / arm J median|','|---|---:|---|---|---|---|']
 for arm,p in out['paired'].items():
  if not p['n']:continue
  fmt=lambda d:'/'.join(str(d[x]) for x in ('gain','loss','both','neither'))
  lines.append(f"|{arm}|{p['n']}|{fmt(p['L'])}|{fmt(p['Z'])}|{p['J_mean_loss']:.6f} {p['bootstrap_intervals']['J_mean_loss']}|{p['mixture']['K0']['overall_median']} / {p['mixture'][arm]['overall_median']}|")
 return '\n'.join(lines)+'\n'
if __name__=='__main__':
 import sys,pathlib
 rows=[json.loads(x) for x in open(sys.argv[1])];o=consume(rows,int(sys.argv[3]) if len(sys.argv)>3 else 2000);p=pathlib.Path(sys.argv[2]);p.mkdir(parents=True,exist_ok=True);(p/'TABLES.json').write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');(p/'TABLES.md').write_text(markdown(o))

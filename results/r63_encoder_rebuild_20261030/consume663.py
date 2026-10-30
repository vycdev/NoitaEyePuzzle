"""Independent consumer: reconstruct saved arm summaries and paired bootstrap."""
import collections,json,pathlib,statistics,sys
import numpy as np
rows=[json.loads(x) for x in open(sys.argv[1])];expected=json.load(open(sys.argv[2]));out=pathlib.Path(sys.argv[4]);index={(r['trial'],r['id']):r for r in rows};ids=sorted({r['trial'] for r in rows});arms=['R_6_3','K0'];floors=['passages','extras','closures','noncommuting','triangle_agreements'];fields=['passages','extras','closures','noncommuting','triangle_agreements','max_offsets','J5','C5','S2','E8','doubles','triangle_failures','UNKNOWN','bin0','bin1','bin2','bin3','bin4']+['floor_'+f for f in floors]
assert len(index)==2*len(ids)
def val(r,f):
 if f.startswith('floor_'):return int(r['floor_hits'][f[6:]])
 if f=='UNKNOWN':return int(r['closure_status']=='UNKNOWN')
 if f.startswith('bin'):
  n=int(f[3:]);return r['bin_hits'][n]/r['bin_opportunities'][n] if r['bin_opportunities'][n] else None
 return r[f]
scopes={}
for sn,scope in enumerate(('all','en','fi')):
 group=[t for t in ids if scope=='all' or index[t,'R_6_3']['language']==scope]
 if not group:continue
 v={'n':len(group),'arms':{},'contrasts':{}}
 for a in arms:
  records=[index[t,a] for t in group];e=[r['E8'] for r in records if r['E8'] is not None];books=collections.Counter(str(r['book']['id']) if isinstance(r['book'],dict) else str(r['book']) for r in records)
  v['arms'][a]={'floor_hits':{f:sum(int(r['floor_hits'][f]) for r in records) for f in floors},'J5':sum(int(r['J5']) for r in records),'C5':sum(int(r['C5']) for r in records),'S2_median':statistics.median(r['S2'] for r in records),'E8_median':statistics.median(e) if e else None,'doubles':sum(r['doubles'] for r in records),'conflicts':sum(r['triangle_failures'] for r in records),'UNKNOWN':sum(r['closure_status']=='UNKNOWN' for r in records),'bins':[{'hits':sum(r['bin_hits'][k] for r in records),'opportunities':sum(r['bin_opportunities'][k] for r in records)} for k in range(5)],'books':dict(books)}
 groups=collections.defaultdict(list)
 for t in group:
  r=index[t,'R_6_3'];groups[(r['language'],str(r['book']['id']) if isinstance(r['book'],dict) else str(r['book']))].append(t)
 rng=np.random.default_rng(663380000+sn);draws=[]
 for _ in range(2000):
  draw=[]
  for one in groups.values():draw.extend(rng.choice(one,size=len(one),replace=True))
  draws.append(draw)
 for f in fields:
  diffs={}
  for t in group:
   x,y=val(index[t,arms[0]],f),val(index[t,arms[1]],f);diffs[t]=None if x is None or y is None else float(x)-float(y)
  values=[x for x in diffs.values() if x is not None]
  if not values:v['contrasts'][f]=None;continue
  boot=[]
  for draw in draws:
   valid=[diffs[t] for t in draw if diffs[t] is not None]
   if valid:boot.append(statistics.mean(valid))
  v['contrasts'][f]={'n_defined':len(values),'mean':statistics.mean(values),'interval95':[float(x) for x in np.quantile(boot,[.025,.975])]}
 scopes[scope]=v
built={'scopes':scopes,'bootstrap':{'replicates':2000,'seed':663380000,'unit':'paired whole block, resampled within language and book','type':'descriptive percentile'},'discrepancies':[{'trial':r['trial'],'arm':r['id'],'detail':r['discrepancies']} for r in rows if r['discrepancies']]}
lines=['|Scope|Arm|n|Floor hits P/X/C/NC/T|J5|C5|S2 median|E8 median|Doubles|Conflicts|UNKNOWN|','|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|']
for scope,v in scopes.items():
 for arm,r in v['arms'].items():lines.append('|'+ '|'.join(map(str,[scope,arm,v['n'],'/'.join(str(r['floor_hits'][f]) for f in floors),r['J5'],r['C5'],r['S2_median'],r['E8_median'],r['doubles'],r['conflicts'],r['UNKNOWN']]))+'|')
md='\n'.join(lines)+'\n';(out/'consumer_summary.json').write_text(json.dumps(built,sort_keys=True,indent=2,allow_nan=False)+'\n');(out/'consumer_table.md').write_text(md)
print(json.dumps({'pass':built==expected and md==pathlib.Path(sys.argv[3]).read_text(),'canonical_json_equal':built==expected,'markdown_equal':md==pathlib.Path(sys.argv[3]).read_text(),'bootstrap_rebuilt':True}))

#!/usr/bin/env python3
"""Independent step 440 recount. No source factory or producer code imports."""
import csv, hashlib, itertools, json, math, pathlib, statistics, sys, time
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon25_two_sided_returns_20261030')
ROOT=pathlib.Path(__file__).resolve().parent
FAMILIES=['DS','FL','IC','GS','ZW']; CELLS=['00','01','10','11']
IDS=['K0']+[f+c for f in FAMILIES for c in CELLS]+['OR0']
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def export(out):
 out.mkdir(parents=True,exist_ok=False)
 manifest=json.loads((P/'GENERATED_MANIFEST.json').read_text())['files']; auth={}
 for n in ['pilot_packets.jsonl','pilot_bootstrap_indices.jsonl']:
  src=P/'generated'/n; entry=next(x for x in manifest if x['path'].endswith('/'+n))
  assert src.stat().st_size==entry['bytes'] and digest(src)==entry['sha256']; auth[n]={'bytes':entry['bytes'],'sha256':entry['sha256']}
 with (P/'generated/pilot_packets.jsonl').open() as fi,(out/'export.jsonl').open('w') as fo:
  for line in fi:
   x=json.loads(line); fo.write(json.dumps({k:x[k] for k in ('id','trial','control','language','S')},separators=(',',':'))+'\n')
 (out/'indices.jsonl').write_bytes((P/'generated/pilot_bootstrap_indices.jsonl').read_bytes())
 dump(out/'authentication.json',auth)
def validate(records,idx):
 assert len(records)==352
 keys=set(); langs={}
 for r in records:
  assert set(r)=={'id','trial','control','language','S'}
  ident=r['id']; base=ident.removesuffix('_NULL'); assert base in IDS
  assert type(r['control']) is bool and r['control']==ident.endswith('_NULL')
  assert r['language'] in ('en','fi') and len(r['S'])==9
  k=(ident,r['trial']); assert k not in keys; keys.add(k)
  if r['trial'] in langs: assert langs[r['trial']]==r['language']
  langs[r['trial']]=r['language']
 trials=sorted(langs); assert len(trials)==8 and list(langs.values()).count('en')==4 and list(langs.values()).count('fi')==4
 assert keys=={(i+suffix,t) for i in IDS for suffix in ('','_NULL') for t in trials}
 assert len(idx)==2000
 for row in idx:
  assert len(row)==8 and all(type(i)==int and 0<=i<8 for i in row)
  assert [langs[trials[i]] for i in row].count('en')==4 and [langs[trials[i]] for i in row].count('fi')==4
 return trials,langs
def counter_a(S):
 hits=[0]*64; opp=[0]*64
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),n)
  if not 0<d<n: continue
  for k in range(1,min(64,n-d-1)+1):
   opp[k-1]+=1; hits[k-1]+=a[d+k]==b[d+k]
 return hits,opp
def counter_b(S):
 pairs=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]; n=min(len(a),len(b)); d=0
   while d<n and a[d]==b[d]: d+=1
   if 0<d<n: pairs.append((a,b,d,n))
 return ([sum(int(a[d+k]==b[d+k]) for a,b,d,n in pairs if d+k<n) for k in range(1,65)], [sum(int(d+k<n) for a,b,d,n in pairs) for k in range(1,65)])
def measure(r):
 h,o=counter_a(r['S']); assert (h,o)==counter_b(r['S'])
 bins=[sum(h[a-1:b]) for a,b in BINS]; s=sum(h[:32]); return {'id':r['id'],'trial':r['trial'],'language':r['language'],'control':r['control'],'hits':h,'opportunities':o,'bins':bins,'S2':s,'E8':sum(h[:8])/s if s else None}
def quant(v,q):
 a=sorted(v); z=(len(a)-1)*q; lo=math.floor(z); hi=math.ceil(z); return a[lo]+(a[hi]-a[lo])*(z-lo)
def factorial(ms,trials,idx):
 data={(r['id'],r['trial']):r for r in ms}; cells={}; effects={}
 for i in IDS:
  cells[i]={}
  for suf in ('','_NULL'):
   rows=[data[i+suf,t] for t in trials]; vals={m:statistics.median([r[m] for r in rows]) for m in ('S2','E8')}
   vals['bins_median']=[statistics.median([r['bins'][k] for r in rows]) for k in range(5)]
   vals['bins_pooled']=[sum(r['bins'][k] for r in rows) for k in range(5)]
   cells[i+suf]=vals
  if i not in (i+suf for suf in ('','_NULL')): pass
 for f in FAMILIES:
  effects[f]={}
  for dial in ('A','B'):
   metrics={}
   for m in ('S2','E8'):
    v=[]
    for t in trials:
     a,b,c,d=[data[f+cell,t][m] for cell in CELLS]
     v.append(((c+d)-(a+b))/2 if dial=='A' else ((b+d)-(a+c))/2)
    boot=[sum(v[i] for i in draw)/8 for draw in idx]
    metrics[m]={'estimate':sum(v)/8,'bootstrap95':[quant(boot,.025),quant(boot,.975)],'paired_group_effects':v}
   target='S2' if dial=='A' else 'E8'; cross='E8' if dial=='A' else 'S2'
   own=abs(metrics[target]['estimate'])/({'S2':66,'E8':.227}[target]); other=abs(metrics[cross]['estimate'])/({'S2':66,'E8':.227}[cross]); lo,hi=metrics[target]['bootstrap95']; sig=lo>0 or hi<0; half=other<own/2
   effects[f][dial]={'target':target,'effects':metrics,'target95_excludes_zero':sig,'own_normalized_abs':own,'cross_normalized_abs':other,'cross_less_than_half':half,'separable':sig and half}
 return cells,effects
def compare(historical,cells,effects,ms):
 errors=[]; checked=0
 def eq(a,b,label):
  nonlocal checked
  checked+=1
  if isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool): ok=abs(a-b)<=1e-9
  else: ok=a==b
  if not ok: errors.append([label,a,b])
 p=historical['pilot']; dial=historical['dial']; rows=historical['cases']; lookup={(r['id'],int(r['trial'])):r for r in rows}
 for r in ms:
  z=lookup[(r['id'],r['trial'])]
  for m in ('S2','E8'): eq(r[m],float(z[m]),f"{r['id']}/{r['trial']}/{m}")
  for k,(a,b) in enumerate(zip(r['bins'],json.loads(z['counts']))): eq(a,b,f"{r['id']}/{r['trial']}/bin{k}")
 if 'scores' in historical:
  scores={(z['id'],z['trial']):z for z in historical['scores']}
  for r in ms:
   z=scores[(r['id'],r['trial'])]
   for key,other in [('hits','lag_counts'),('opportunities','opportunities')]:
    for k,(a,b) in enumerate(zip(r[key],z[other])): eq(a,b,f"{r['id']}/{r['trial']}/{key}/{k+1}")
 for ident,v in cells.items():
  for m in ('S2','E8'): eq(v[m],p['cells'][ident][m]['median'],ident+'/'+m)
  for k in range(5):
   eq(v['bins_median'][k],p['cells'][ident]['lag_profile_medians'][k],ident+'/medianbin'+str(k)); eq(v['bins_pooled'][k],p['cells'][ident]['lag_profile_pooled'][k],ident+'/pooledbin'+str(k))
 for f in FAMILIES:
  for c in CELLS:
   for m in ('S2','E8'): eq(cells[f+c][m],dial['cells'][f][c][m],f+'/'+c+'/'+m)
  for d in ('A','B'):
   a=effects[f][d]; b=dial['effects'][f]['dials'][d]
   for k in ('target','target95_excludes_zero','own_normalized_abs','cross_normalized_abs','cross_less_than_half','separable'): eq(a[k],b[k],f+'/'+d+'/'+k)
   for m in ('S2','E8'):
    for k in ('estimate','bootstrap95','paired_group_effects'):
     av=a['effects'][m][k]; bv=b['effects'][m][k]
     if isinstance(av,list):
      for j,(x,y) in enumerate(zip(av,bv)): eq(x,y,f+'/'+d+'/'+m+'/'+k+str(j))
     else: eq(av,bv,f+'/'+d+'/'+m+'/'+k)
  eq(any(effects[f][d]['separable'] for d in ('A','B')),dial['effects'][f]['separable'],f+'/separable')
 if 'selection' in historical:
  screen=historical['selection']['screen']; passed=[]
  for f in FAMILIES:
   for c in CELLS:
    ident=f+c; v=cells[ident]; checks={'E8':v['E8']<=.30,'S2':v['S2']<=150,'triangle':p['cells'][ident]['floor_hits']['triangle_agreements']>=3,'separable_family':any(effects[f][d]['separable'] for d in ('A','B'))}
    for k in checks: eq(checks[k],screen[ident]['checks'][k],ident+'/screen/'+k)
    eq(all(checks.values()),screen[ident]['pass_'],ident+'/screen/pass');
    if all(checks.values()): passed.append(ident)
  eq(passed,historical['selection']['eligible_ignoring_controls'],'selection/eligible')
  if not passed: eq([],historical['selection']['selected'],'selection/selected')
  eq(.23<=cells['K0']['E8']<=.57,True,'control/K0')
  eq(cells['OR0']['S2']-cells['K0']['S2']>150,True,'control/OR0')
 return {'checked':checked,'errors':errors,'unavailable':'injected397 and triangle floors are shared, not independently measured'}
def prose(cells,effects):
 out=['Independent factorial recount','']
 for f in FAMILIES:
  a=effects[f]['A']; b=effects[f]['B']; out.append(f"{f}: A S2 {a['effects']['S2']['estimate']:.9f}; B E8 {b['effects']['E8']['estimate']:.9f}; family separable {a['separable'] or b['separable']}.")
 passes=[i for i in IDS if i not in ('K0','OR0') and cells[i]['E8']<=.30 and cells[i]['S2']<=150]
 out.append('Joint E8/S2 eligible: '+(', '.join(passes) if passes else 'none')+'.')
 return '\n'.join(out)+'\n'
def load_export(out):
 return [json.loads(x) for x in (out/'export.jsonl').read_text().splitlines()],[json.loads(x) for x in (out/'indices.jsonl').read_text().splitlines()]
def main():
 cmd=sys.argv[1]; out=pathlib.Path(sys.argv[2])
 if cmd=='export': export(out); return
 records,idx=load_export(out); trials,langs=validate(records,idx)
 dump(out/'index_map.json',[{'index':i,'trial':t,'language':langs[t]} for i,t in enumerate(trials)])
 if cmd=='pilot':
  chosen=[next(r['trial'] for r in records if r['language']==lang) for lang in ('en','fi')]; t=time.monotonic(); ms=[measure(r) for r in records if r['trial'] in chosen]; assert len(ms)==88
  dump(out/'pilot.json',{'trials':chosen,'records':len(ms),'seconds':time.monotonic()-t}); return
 if cmd=='full':
  ms=[measure(r) for r in records]; cells,effects=factorial(ms,trials,idx); dump(out/'measurements.json',ms); dump(out/'factorial.json',{'cells':cells,'effects':effects}); (out/'report.txt').write_text(prose(cells,effects)); dump(out/'seal.json',{n:digest(out/n) for n in ('measurements.json','factorial.json','report.txt')}); return
 if cmd=='compare':
  seal=json.loads((out/'seal.json').read_text()); assert all(digest(out/n)==h for n,h in seal.items())
  ms=json.loads((out/'measurements.json').read_text()); z=json.loads((out/'factorial.json').read_text())
  with (P/'PILOT_CASES.csv').open() as f: rows=list(csv.DictReader(f))
  historical={'cases':rows,'pilot':json.loads((P/'PILOT.json').read_text()),'dial':json.loads((P/'DIAL_TABLE.json').read_text()),'selection':json.loads((P/'SELECTION.json').read_text()),'scores':[json.loads(line) for line in (P/'generated/pilot_scores.jsonl').read_text().splitlines()]}
  dump(out/'comparison.json',compare(historical,z['cells'],z['effects'],ms)); return
 raise ValueError(cmd)
if __name__=='__main__': main()

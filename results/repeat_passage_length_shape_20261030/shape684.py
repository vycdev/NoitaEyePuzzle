#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 684: frozen descriptive group histograms, no Eye input."""
import collections, hashlib, json, math, os, pathlib, random, sys, time
from fractions import Fraction
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030')
ARMS=['K0','R_6_3','R_8_0','R_6_2','R_4_3']; TARGET={'Q_share':Fraction(13,18),'B_share':Fraction(8,18),'B':Fraction(8),'at28':Fraction(8),'at28_share':Fraction(8,18)}
def save(name,obj): (D/name).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for c in iter(lambda:f.read(4*1024*1024),b''):h.update(c)
 return h.hexdigest()
def route_a(H):
 return dict(sorted(collections.Counter(int(h['length']) for h in H).items()))
def route_b(H):
 c=collections.Counter()
 for h in H:
  assert h['i']<h['j'] and h['end']-h['start']==h['other_end']-h['other_start'] and h['end']>h['start']
  c[len(range(h['start'],h['end']))]+=1
 return dict(sorted(c.items()))
def metrics(h):
 h={int(k):v for k,v in h.items()};p=sum(h.values());q=sum(v for k,v in h.items() if k<=28);b=max(h.values(),default=0);a=h.get(28,0)
 return {'P':p,'Q':q,'Q_share':Fraction(q,p) if p else None,'B':b,'B_share':Fraction(b,p) if p else None,'at28':a,'at28_share':Fraction(a,p) if p else None}
def quant(v,p):
 if not v:return None
 return sorted(v)[max(0,math.ceil(p*len(v))-1)]
def placement(vals,target):
 vs=[v for v in vals if v is not None];n=len(vs);below=sum(x<target for x in vs);eq=sum(x==target for x in vs);hi=n-below-eq
 lo=quant(vs,.025);up=quant(vs,.975)
 return dict(n=n,missing=len(vals)-n,below=below,equal=eq,above=hi,mid_cdf=float(Fraction(2*below+eq,2*n)) if n else None,central95=[float(lo),float(up)] if n else None,in_band=bool(lo<=target<=up) if n else None,resolution=1/n if n else None)
def validate(rows,expected=None):
 seen=set(); by=collections.defaultdict(dict)
 for r in rows:
  k=(r['trial'],r['id']);assert k not in seen,('duplicate',k);seen.add(k)
  assert r['id'] in ARMS and r['language'] in ('en','fi') and r['book_language']==r['language'];assert r['id'] not in by[r['trial']]
  by[r['trial']][r['id']]=r
 for t,arms in by.items():
  assert 'K0' in arms and 'R_6_3' in arms
  assert len({(x['language'],x['book']) for x in arms.values()})==1
  assert set(arms) in (set(ARMS),set(ARMS[:2]))
 if expected: assert collections.Counter(r['id'] for r in rows)==collections.Counter(expected)
 return by
def group(rows):
 return {k:placement([metrics(r['hist'])[k] for r in rows],t) for k,t in TARGET.items()}
def dist(rows):
 out={}
 for k in ['P','Q','Q_share','B','B_share','at28','at28_share']:
  vals=[metrics(r['hist'])[k] for r in rows];v=[x for x in vals if x is not None]
  out[k]={'n':len(v),'missing':len(vals)-len(v),'quantiles':{str(q):float(quant(v,q)) if v else None for q in [.025,.25,.5,.75,.975]},'values':dict(sorted(collections.Counter(str(x) for x in v).items()))}
 return out
def tables(rows):
 validate(rows)
 out={}
 for scope in ['all','en','fi']:
  out[scope]={}
  for arm in ARMS:
   rr=[r for r in rows if r['id']==arm and (scope=='all' or r['language']==scope)]; cc=[r for r in rr if r['corner']]
   books={}
   for book in sorted({str(r['book']) for r in rr}):
    bb=[r for r in cc if str(r['book'])==book]; books[book]={'corners':len(bb),'Q_share_median':float(quant([metrics(r['hist'])['Q_share'] for r in bb if metrics(r['hist'])['Q_share'] is not None],.5)) if any(metrics(r['hist'])['P'] for r in bb) else None,'B_share_median':float(quant([metrics(r['hist'])['B_share'] for r in bb if metrics(r['hist'])['B_share'] is not None],.5)) if any(metrics(r['hist'])['P'] for r in bb) else None}
   out[scope][arm]={'allocation':len(rr),'corners':len(cc),'placement':group(cc),'overall':dist(rr),'corner_distribution':dist(cc),'books':books}
 return out
def controls():
 h={27:1,28:2,29:1};m=metrics(h);assert (m['P'],m['Q'],m['B'],m['at28'])==(4,3,2,2)
 assert metrics({24:2,28:1,100:1})['Q_share']==Fraction(3,4) and metrics({24:3,28:1})['B']==3
 assert metrics({})['Q_share'] is None and metrics({})['B']==0
 assert placement([Fraction(1,2),Fraction(1,2),Fraction(1)],Fraction(1,2))['mid_cdf']==1/3
 H=[dict(i=0,j=1,start=4,end=32,other_start=9,other_end=37,length=28)];assert route_a(H)==route_b(H)=={28:1}
 def row(t,a,h,language='en',book=1,corner=True):return dict(trial=t,id=a,hist=h,language=language,book=book,book_language=language,corner=corner)
 rr=[row(t,a,{28:8,25:5,30:5}) for t in range(2) for a in ARMS];validate(rr)
 p=group(rr);assert p['Q_share']['equal']==10 and p['B_share']['equal']==10
 shifted=[dict(x,hist={30:18}) for x in rr];p=group(shifted);assert p['Q_share']['below']==10 and p['B_share']['above']==10
 for bad in [rr+[rr[0]],rr[1:],rr+[row(3,'bad',{})], [dict(x,book_language='fi') if i==0 else x for i,x in enumerate(rr)]]:
  try:validate(bad);raise RuntimeError('mutant survived')
  except AssertionError:pass
 assert group([])['Q_share']['n']==0
 # unequal legitimate allocation; whole blocks, never individual passages
 validate(rr+[row(3,a,{24:1}) for a in ARMS[:2]])
 mutants={'inclusive27':sum(v for k,v in h.items() if k<=27)!=m['Q'],'inclusive_endpoint':len(range(4,33))!=28,'character_weighting':Fraction(27+28*2,27+28*2+29)!=m['Q_share'],'fixed_bin':metrics({24:3,28:1})['at28']!=metrics({24:3,28:1})['B'],'tie_without_half':placement([Fraction(1,2)]*2,Fraction(1,2))['mid_cdf']!=0}
 assert all(mutants.values());save('CONTROLS.json',{'status':'PASS','mutants_rejected':mutants,'fixture':'identical and shifted full allocation; varying P, empty, unequal, duplicate/missing/arm/language'});print('controls pass')
if __name__=='__main__':
 if sys.argv[1]=='controls':controls()

def authenticate():
 manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text()); lookup={x['path']:x for x in manifest['files']}; names=['generated/main/jobs.json','generated/main/packets.jsonl','generated/main/rows.jsonl']
 records=[]
 for name in names:
  p=SRC/name; ref=lookup['results/repeat_map_delay_tension_20261030/'+name]; got=sha(p); assert p.stat().st_size==ref['bytes'] and got==ref['sha256'];records.append({'path':str(p),'bytes':p.stat().st_size,'sha256':got})
 for name in ['TARGET_RECOUNT.json','PROTOCOL_661.json','PRE_FRESH_SEAL.json','AUTHENTICATION.json','VALIDATION.json']:
  p=SRC/name;records.append({'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)})
 save('INPUTS.json',{'status':'main files match committed manifest','files':records,'factory_authentication':'Step 661 AUTHENTICATION and PRE_FRESH_SEAL archived; no other clone writes','target_histogram':{'25':3,'26':1,'27':1,'28':8,'30':1,'33':3,'34':1}})
def census(limit=None):
 jobs=json.loads((SRC/'generated/main/jobs.json').read_text());j={(x['id'],x['trial']):x for x in jobs}; assert len(j)==len(jobs)==45056
 output=G/('pilot.jsonl' if limit else 'groups.jsonl');n=0;start=time.monotonic();block=set();books=set()
 with open(SRC/'generated/main/packets.jsonl') as fp,open(SRC/'generated/main/rows.jsonl') as fr,output.open('w') as out:
  for pl,rl in zip(fp,fr):
   p=json.loads(pl);r=json.loads(rl);k=(p['id'],p['trial']); assert k==(r['id'],r['trial']) and k in j and p['language']==r['language']==p['book']['language'] and p['book']==r['book']
   a=route_a(p['H']);b=route_b(p['H']); assert a==b and {str(k):v for k,v in a.items()}==r['passage_histogram'] and sum(a.values())==r['passages']
   row={'id':p['id'],'trial':p['trial'],'language':p['language'],'book':p['book']['id'],'book_language':p['book']['language'],'corner':r['group_corner'],'hist':a,'source_hash':p['source_hash']}
   out.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n');n+=1;block.add(p['trial']);books.add((p['language'],p['book']['id']))
   if limit and len(block)>=limit and n%5==0:break
  if not limit:assert not fp.readline() and not fr.readline() and n==len(j)
 rows=[json.loads(x) for x in output.open()];by=validate(rows,None if limit else {'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096})
 for t,arms in by.items():assert len({x['source_hash'] for x in arms.values()})==1
 receipt={'packets':n,'blocks':len(block),'books':sorted(books),'seconds':time.monotonic()-start,'routes_agree':True,'pairing_source_hash_agrees':True};save('PILOT.json' if limit else 'CENSUS.json',receipt);return rows,receipt
if __name__=='__main__':
 if sys.argv[1]=='auth':authenticate()
 if sys.argv[1]=='pilot':census(18)
 if sys.argv[1]=='census':census()

def bootstrap(rows,rep=2000):
 import numpy as np
 by=validate(rows);strata=collections.defaultdict(list)
 for t,a in by.items():
  r=a['K0'];strata[(r['language'],str(r['book']),len(a))].append(t)
 keys=[(s,a,k) for s in ('all','en','fi') for a in ARMS for k in ('Q_share','B_share')]; vals={k:[] for k in keys};undef=collections.Counter(); rng=np.random.default_rng(6841030)
 arrays={}
 for key,ts in strata.items():
  mat=np.zeros((len(ts),len(ARMS),3),dtype=np.int8)
  for i,t in enumerate(ts):
   for ai,a in enumerate(ARMS):
    if a in by[t]:
     r=by[t][a];m=metrics(r['hist'])
     if r['corner'] and m['P']:
      mat[i,ai,0]=1;mat[i,ai,1]=(-1 if m['Q_share']<TARGET['Q_share'] else 0 if m['Q_share']==TARGET['Q_share'] else 1);mat[i,ai,2]=(-1 if m['B_share']<TARGET['B_share'] else 0 if m['B_share']==TARGET['B_share'] else 1)
  arrays[key]=mat
 for _ in range(rep):
  count={k:[0,0,0] for k in keys}
  for (lang,book,alloc),mat in arrays.items():
   sampled=mat[rng.integers(0,len(mat),size=len(mat))]
   for ai,a in enumerate(ARMS):
    mask=sampled[:,ai,0].astype(bool)
    for mi,k in enumerate(('Q_share','B_share'),1):
     x=sampled[mask,ai,mi];counts=[len(x),int((x<0).sum()),int((x==0).sum())]
     for s in ('all',lang):
      v=count[s,a,k]
      for z in range(3):v[z]+=counts[z]
  for k,(n,below,eq) in count.items():
   if n:vals[k].append((below+eq/2)/n)
   else:undef[k]+=1
 return {'replicates':rep,'seed':6841030,'strata':{str(k):len(v) for k,v in strata.items()},'intervals':{'/'.join(k):{'nearest_rank_95':[quant(v,.025),quant(v,.975)] if v else None,'defined':len(v),'undefined':undef[k]} for k,v in vals.items()}}
def render(tab,boot):
 lines=['| Scope | Arm | Allocation | Corners | Q/P below = above; mid-CDF; central 95% | B/P below = above; mid-CDF; central 95% |','|---|---|---:|---:|---|---|']
 for s in ('all','en','fi'):
  for a in ARMS:
   r=tab[s][a];f=lambda p:f"{p['below']}/{p['equal']}/{p['above']}; {p['mid_cdf']:.6f}; {p['central95']}" if p['n'] else 'undefined'
   lines.append(f"| {s} | {a} | {r['allocation']} | {r['corners']} | {f(r['placement']['Q_share'])} | {f(r['placement']['B_share'])} |")
 return '\n'.join(lines)+'\n'
def consume():
 rows=[json.loads(x) for x in (G/'groups.jsonl').open()];start=time.monotonic();tab=tables(rows);boot=bootstrap(rows);(D/'TABLES.json').write_text(json.dumps(tab,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');save('BOOTSTRAP.json',boot);(D/'TABLES.md').write_text(render(tab,boot));save('CONSUMER_TIME.json',{'seconds':time.monotonic()-start})
if __name__=='__main__' and sys.argv[1]=='consume':consume()

#!/usr/bin/env python3
import itertools, random, json, hashlib, time, os, sys, collections, math
from pathlib import Path
ROOT=Path(__file__).resolve().parent
R=(0,2,4); I=tuple(range(7)); SW=list(itertools.combinations(range(7),2)); WORDS=list(itertools.product(range(3),repeat=8))
def dump(x): return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def rotate(c,k):
 p=list(I)
 for i,x in enumerate(c): p[x]=c[(i+k)%len(c)]
 return tuple(p)
def compose(p,q): return tuple(p[q[i]] for i in I)
def banks():
 q=tuple((i+1)%7 for i in I)
 ap=[rotate((0,1,2,3,4,5),2*a) for a in range(3)]
 op=[compose(rotate((0,2,4),a),rotate((1,3,5),-a)) for a in range(3)]
 out=[('AP10',q,ap,None),('OR10',q,op,None)]
 for c0,c1,c2 in itertools.product(range(3),range(3),(1,2)):
  out.append(('PC9',q,[rotate((0,2,4),(c0+c1*a+c2*a*a)%3) for a in range(3)],(c0,c1,c2)))
 return out
def actions(q,ts): return [compose(q,t) for t in ts]
def legal(q,ts):
 u=actions(q,ts); return all(u[a][R[b]]!=R[a] for a in range(3) for b in range(3))
def dist(p):
 seen=set(); cycles=0
 for i in I:
  if i not in seen:
   cycles+=1; j=i
   while j not in seen: seen.add(j); j=p[j]
 return 7-cycles
def deck(q,ts,w):
 u=actions(q,ts); l=list(I); r=list(I)
 l=[l[x] for x in u[0]]; r=[r[x] for x in u[1]]
 eq=[]; ls=[]; rs=[]
 for a in w:
  x=l[R[a]]; y=r[R[a]]; ls.append(x); rs.append(y); eq.append(x==y)
  l=[l[x] for x in u[a]]; r=[r[x] for x in u[a]]
 return eq,ls,rs
def face(q,ts,w):
 # inverse mapping: for each face, its present location; inverse U moves locations
 inv=[]
 for a in range(3):
  v=[0]*7
  for i in I: v[q[ts[a][i]]]=i
  inv.append(v)
 l=inv[0][:]; r=inv[1][:]; eq=[]; ls=[]; rs=[]
 for a in w:
  x=l.index(R[a]); y=r.index(R[a]); ls.append(x); rs.append(y); eq.append(x==y)
  l=[inv[a][x] for x in l]; r=[inv[a][x] for x in r]
 return eq,ls,rs
def census(q,ts):
 # Independent reducers consume physical per-word outputs separately.
 one=collections.Counter(); two=collections.Counter(); first=None
 for w in WORDS:
  e,l,r=deck(q,ts,w); f,x,y=face(q,ts,w)
  if (e,l,r)!=(f,x,y): raise ValueError(('engine',w,e,f,l,x,r,y))
  early=sum(e[:2]); total=sum(e); support=len(set(l)); no=(early==0); later=no and total>0
  one.update({'early':early,'total':total,'support':support,'no_early':no,'no_early_later':later,'words':1,'pmf'+str(support):1})
  ee=sum(int(z) for z in f[:2]); tt=sum(int(z) for z in f); ss=len(set(x))
  two['early']+=ee; two['total']+=tt; two['support']+=ss; two['no_early']+=int(ee==0); two['no_early_later']+=int(ee==0 and tt>0); two['words']+=1; two['pmf'+str(ss)]+=1
  if early and first is None: first={'word':w,'left':l,'right':r,'equal':e}
 if one!=two: raise ValueError('reducer disagreement')
 return {'counts':dict(sorted(one.items())), 'first_early':first}
def trans(t,pair):
 x,y=pair; return tuple(y if z==x else x if z==y else z for z in t)
def sample():
 rng=random.Random(420100000); rows=[]; rejected=0
 while len(rows)<256:
  q=list(I); rng.shuffle(q); tapes=[]; ts=[]
  for a in range(3):
   t=I; tape=[]
   for _ in range(8):
    pair=SW[rng.randrange(21)]; tape.append(pair); t=trans(t,pair)
   tapes.append(tape); ts.append(t)
  if not legal(q,ts): rejected+=1; continue
  rows.append({'q':q,'tapes':tapes,'ts':ts,'rejected_before':rejected}); rejected=0
 return rows,rejected
def walk():
 d={I:1}
 for _ in range(8):
  nxt=collections.Counter()
  for p,n in d.items():
   for pair in SW: nxt[trans(p,pair)]+=n
  d=nxt
 assert sum(d.values())==21**8 and all(dist(p)%2==0 for p in d)
 return {'total':sum(d.values()),'states':len(d),'weights_by_distance':dict(sorted(collections.Counter({str(k):sum(v for p,v in d.items() if dist(p)==k) for k in (0,2,4,6)}).items())), 'min_weight':min(d.values()),'max_weight':max(d.values()),'identity_weight':d[I], 'distinct_weights':len(set(d.values()))}
def aggregate(rows):
 c=collections.Counter({k:0 for k in ('words','early','total','support','no_early','no_early_later')})
 for row in rows: c.update(row['result']['counts'])
 n=c['words']; return {'counts':dict(sorted(c.items())),'early_over_total':f"{c['early']}/{c['total']}",'mean_support':f"{c['support']}/{n}",'pmf':{str(i):c['pmf'+str(i)] for i in range(1,8)}}
def report(data):
 lines=['EXACT_STRUCTURED_WITH_FINITE_K0_CONTROL','']
 for name in ('AP10','OR10','PC9','K0'):
  a=data['summary'][name]; c=a['counts']; lines.append(f"{name}: words={c['words']}; early={c['early']}; total={c['total']}; support={c['support']}; early/total={a['early_over_total']}; mean support={a['mean_support']}; PMF={dump(a['pmf']).strip()}; no early={c['no_early']}; no early with later={c['no_early_later']}.")
 return '\n'.join(lines)+'\n'
def build():
 structured=banks(); draws,tail=sample(); rows=[]
 for i,(name,q,ts,par) in enumerate(structured):
  assert legal(q,ts) and all(dist(t)<=8 and dist(t)%2==0 for t in ts)
  rows.append({'id':f'{name}:{i}', 'family':name,'q':q,'ts':ts,'parameter':par,'result':census(q,ts)})
  print('structured',i,flush=True)
 for i,b in enumerate(draws):
  assert all(dist(tuple(t))%2==0 and dist(tuple(t))<=8 for t in b['ts'])
  rows.append({'id':f'K0:{i}', 'family':'K0',**b,'result':census(b['q'],b['ts'])})
  if i%32==0: print('K0',i,flush=True)
 summaries={name:aggregate([r for r in rows if r['family']==name]) for name in ('AP10','OR10','PC9','K0')}
 counts=collections.Counter(tuple(tuple(x) for x in [r['q']]+r['ts']) for r in rows if r['family']=='K0')
 krows=[r for r in rows if r['family']=='K0']; variability={key:{'min':min(r['result']['counts'][key] for r in krows),'max':max(r['result']['counts'][key] for r in krows)} for key in ('early','total','support','no_early','no_early_later')}
 return {'rows':rows,'summary':summaries,'walk':walk(),'k0':{'rejected':sum(b['rejected_before'] for b in draws)+tail,'unique_banks':len(counts),'multiplicity_histogram':dict(sorted(collections.Counter(counts.values()).items())),'bank_ranges':variability},'status':'EXACT_STRUCTURED_WITH_FINITE_K0_CONTROL'}
def save(data,out):
 out.mkdir(parents=True,exist_ok=True); raw=dump(data); (out/'counts.json').write_text(raw); (out/'summary.txt').write_text(report(data)); (out/'hashes.json').write_text(dump({'counts_sha256':sha(raw),'summary_sha256':sha(report(data))}))
def validate(out,truth):
 raw=(out/'counts.json').read_text(); h=json.loads((out/'hashes.json').read_text()); assert h['counts_sha256']==sha(raw); data=json.loads(raw)
 # Compare every cell and physical key against regenerated expected data, including words implied by the frozen exhaustive ordering.
 assert data==truth
 assert (out/'summary.txt').read_text()==report(data); assert h['summary_sha256']==sha(report(data))
 return True
def fixtures():
 bs=banks(); checks=0
 for name,q,ts,par in bs:
  assert legal(q,ts)
  for n in range(6):
   for w in itertools.product(range(3),repeat=n):
    assert deck(q,ts,w)==face(q,ts,w); checks+=1
 # Explicit fork: AP left U0(0)=1, right U1(0)=3. Emit before next update.
 name,q,ts,_=bs[0]; eq,l,r=deck(q,ts,(0,)*8)
 assert l==[1,2,3,4,5,6,0,1] and r==[3,4,5,6,1,2,0,3]
 assert [eq[i-1] for i in (1,2,3,8)]==[False,False,False,False] and len(set(l))==7
 # Bijective face relabeling preserves equality/support and relabels symbols.
 ren=(4,1,6,0,3,2,5); assert [ren[x] for x in l]==[1,6,0,3,2,5,4,1]
 # Nonzero physical early match; it is not a fabricated reducer table.
 eq,l,r=deck(bs[2][1],bs[2][2],(0,)*8); assert eq[:2]==[False,True] and l[1]==r[1]==2
 assert len(bs)==20 and len(set(tuple(tuple(t) for t in b[2]) for b in bs[2:]))==18
 # Exercise the actual serialization, weighted aggregation, status/prose and rehashed mutation rejection.
 synthetic=[]
 for i,b in enumerate(bs[:3]):
  q,ts=b[1:3]; result=census(q,ts); synthetic.append({'id':str(i),'family':('AP10','OR10','PC9')[i], 'q':q,'ts':ts,'result':result})
 # unequal multiplicities prove named weighting, and an altered implied word fingerprint is detected.
 sample_rows=synthetic+[dict(synthetic[2],id='3')]; s=aggregate(sample_rows); assert s['counts']['words']==4*6561
 truth={'rows':sample_rows,'summary':{n:aggregate([r for r in sample_rows if r['family']==n]) for n in ('AP10','OR10','PC9','K0')},'status':'EXACT_STRUCTURED_WITH_FINITE_K0_CONTROL','word_order':'lexicographic product(range(3), repeat=8)'}
 import tempfile, copy
 passed=[]
 with tempfile.TemporaryDirectory(dir=ROOT/'generated') as tmp:
  out=Path(tmp); save(truth,out); validate(out,json.loads(dump(truth)))
  for kind in ('missing','duplicate','key','word','count','weight','update_order'):
   x=copy.deepcopy(truth)
   if kind=='missing': x['rows'].pop()
   if kind=='duplicate': x['rows'].append(x['rows'][0])
   if kind=='key': x['rows'][0]['q']=list(reversed(x['rows'][0]['q']))
   if kind=='word': x['word_order']='reversed'
   if kind=='count': x['rows'][0]['result']['counts']['early']+=1
   if kind=='weight': x['summary']['PC9']=aggregate([x['rows'][2]])
   if kind=='update_order': x['rows'][0]['result']['counts']['total']+=1
   save(x,out)
   try: validate(out,json.loads(dump(truth)))
   except AssertionError: passed.append(kind)
   else: raise AssertionError(kind)
 return {'short_words_engine_comparisons':checks,'mutation_rejections':passed,'nonzero_physical_control':{'word':[0]*8,'left':l,'right':r,'equality':eq},'named_pc9':18,'effective_pc9':18}
def pilot():
 durations={}; results=[]
 for name,q,ts,par in banks()[:3]:
  per={}
  for fun in (deck,face):
   start=time.monotonic(); check=0
   for w in WORDS:
    e,l,r=fun(q,ts,w); check+=sum(e)+len(set(l))
   per[fun.__name__]=time.monotonic()-start; per[fun.__name__+'_checksum']=check
  assert per['deck_checksum']==per['face_checksum']; start=time.monotonic(); result=census(q,ts); per['combined_reducers']=time.monotonic()-start
  assert result['counts']['words']==3**8 and legal(q,ts); results.append({'name':name,'parameter':par,'result':result}); durations[name]=per
 return {'timings':durations,'cells':results}
if __name__=='__main__':
 stage=sys.argv[1]; out=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'generated'/'run'
 start=time.monotonic(); print('start',stage,time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),flush=True)
 if stage=='fixtures': result=fixtures(); out.mkdir(parents=True,exist_ok=True); (out/'fixtures.json').write_text(dump(result))
 elif stage=='pilot': result=pilot(); out.mkdir(parents=True,exist_ok=True); (out/'pilot.json').write_text(dump(result))
 elif stage=='build': result=build(); save(result,out)
 elif stage=='verify':
  result=build(); result=json.loads(dump(result)); validate(out,result); rebuild=out.parent/'rebuild'; save(result,rebuild); assert (out/'counts.json').read_bytes()==(rebuild/'counts.json').read_bytes(); assert (out/'summary.txt').read_bytes()==(rebuild/'summary.txt').read_bytes()
 else: raise ValueError(stage)
 print('finish',stage,'seconds',time.monotonic()-start,time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),flush=True)

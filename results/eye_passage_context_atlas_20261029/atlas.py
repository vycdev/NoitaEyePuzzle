#!/usr/bin/env python3
"""Step 286 frozen passage context atlas; no search, no key or plaintext inference."""
import argparse, collections, hashlib, itertools, json, pathlib, random, time
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
FIXED=[24,24,24,5,9,5,20,20,20]
CUTS=[0,24,24,2,5,5,9,20,20]
LENS=[1,2,4,8,12,16,24,32]
HASH='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
def dump(x): return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def save(p,x): pathlib.Path(p).write_bytes(dump(x))
def sig(s):
 d={}; out=[]
 for x in s:
  if x not in d: d[x]=len(d)
  out.append(d[x])
 return out
def direct(a,b,base=()):
 f=dict(base); inv={v:k for k,v in base}
 for x,y in zip(a,b):
  if (x in f and f[x]!=y) or (y in inv and inv[y]!=x):
   return None,{'source':x,'target':y,'source_expected':f.get(x),'target_expected_source':inv.get(y)}
  f[x]=y; inv[y]=x
 return sorted([list(t) for t in f.items()]),None
def first_mismatch(a,b):
 for k,(x,y) in enumerate(zip(a,b)):
  if x!=y:return {'kind':'mismatch','index':k,'source':x,'target':y}
 return {'kind':'boundary','index':min(len(a),len(b)),'source_end':len(a)==min(len(a),len(b)),'target_end':len(b)==min(len(a),len(b))}
def side(a,b,c,d,arrows,side):
 # Adjacent-first; reverse left for matching growth. Signatures always natural order.
 if side=='left': aa=a[:c][::-1]; bb=b[:d][::-1]
 else: aa=a[c:]; bb=b[d:]
 avail=min(len(aa),len(bb))
 def natural(x,n): return list(reversed(x[:n])) if side=='left' else x[:n]
 table=[]
 for wanted in LENS:
  n=min(wanted,avail); x=natural(aa,n);y=natural(bb,n)
  m,err=direct(x,y,arrows)
  table.append({'requested':wanted,'available_source':len(aa),'available_target':len(bb),'used':n,'clipped':n<wanted,'source_signature':sig(x),'target_signature':sig(y),'reset_equal':sig(x)==sig(y),'core_compatible':err is None,'obstruction':err})
 # Core retained, independent direction, adjacent-first.
 f=arrows; n=0; conflict=None
 for x,y in zip(aa,bb):
  new,err=direct([x],[y],f)
  if err: conflict=err;break
  f=new;n+=1
 core={'length':n,'termination':{'kind':'conflict',**conflict} if conflict else {'kind':'boundary','source_end':n==len(aa),'target_end':n==len(bb)},'extended_map':f}
 # Reset maximal flank by first-occurrence signatures, separate from core.
 n=0
 for k in range(1,avail+1):
  if sig(natural(aa,k))!=sig(natural(bb,k)):break
  n=k
 x=natural(aa,n);y=natural(bb,n); _,ob=direct(x,y,arrows)
 reset={'length':n,'source_signature':sig(x),'target_signature':sig(y),'compatible_with_core':ob is None,'concatenation_obstruction':ob,'termination':{'kind':'boundary','source_end':n==len(aa),'target_end':n==len(bb)} if n==avail else {'kind':'pattern_conflict','next_source':aa[n],'next_target':bb[n]}}
 return {'core':core,'reset':reset,'table':table}
def overlaps(cat):
 # Passage nodes adjacent if any intervals overlap on a common body.
 adj={p['id']:set() for p in cat}; cover={n:set() for n in NAMES}
 def intervals(p):return [(p['i'],p['start'],p['end']),(p['j'],p['other_start'],p['other_end'])]
 for p in cat:
  for i,s,e in intervals(p):cover[NAMES[i]].update(range(s,e))
 for p,q in itertools.combinations(cat,2):
  if any(i==j and max(s,u)<min(e,v) for i,s,e in intervals(p) for j,u,v in intervals(q)):
   adj[p['id']].add(q['id']);adj[q['id']].add(p['id'])
 comps=[];seen=set()
 for k in adj:
  if k in seen:continue
  stack=[k]; comp=[];seen.add(k)
  while stack:
   t=stack.pop();comp.append(t)
   for z in sorted(adj[t]):
    if z not in seen:seen.add(z);stack.append(z)
  comps.append(sorted(comp))
 return {'components':comps,'unique_endpoint_coverage':{n:len(v) for n,v in cover.items()},'total_unique_endpoint_coverage':sum(map(len,cover.values()))}
def row(body,p,check_catalogue=True):
 i,j=p['i'],p['j'];s,t=p['start'],p['other_start'];e,u=p['end'],p['other_end'];a,b=body[i],body[j]
 assert 0<=i<j<9 and 0<=s<e<=len(a) and 0<=t<u<=len(b) and e-s==u-t==p['length'] and t-s==p['offset']
 x,y=a[s:e],b[t:u]; arrows,err=direct(x,y);assert not err and sig(x)==sig(y)
 if check_catalogue:
  assert arrows==p['arrows'] and len(arrows)==p['distinct'] and sum(v==w for v,w in zip(x,y))==p['literal_equalities']
  assert s>=CUTS[i] and t>=CUTS[j] and len(x)>=24 and sum(v==w for v,w in zip(x,y))*4<=len(x) and len(x)-len(arrows)>=3
 literal=0
 while literal<min(s,t) and a[s-1-literal]==b[t-1-literal]:literal+=1
 prev={'kind':'boundary','source_end':literal==s,'target_end':literal==t} if literal==min(s,t) else {'kind':'mismatch','source':a[s-1-literal],'target':b[t-1-literal],'source_index':s-1-literal,'target_index':t-1-literal}
 return {'id':p['id'],'bodies':[NAMES[i],NAMES[j]],'coordinates':[[s,e],[t,u]],'offset':t-s,'length':len(x),'distinct':len(arrows),'repeat_constraints':len(x)-len(arrows),'literal_equalities':sum(v==w for v,w in zip(x,y)),'forward_map':arrows,'inverse_map':sorted([[v,k] for k,v in arrows]),'support':{'source':[k for k,v in arrows],'target':sorted(v for k,v in arrows)},'core_signature':sig(x),'fixed_opening_cuts':[FIXED[i],FIXED[j]],'detector_cuts':[CUTS[i],CUTS[j]],'start_minus_fixed_cuts':[s-FIXED[i],t-FIXED[j]],'start_minus_detector_cuts':[s-CUTS[i],t-CUTS[j]],'common_reset_prefix':first_mismatch(a,b),'literal_aligned_preceding_suffix':literal,'preceding_termination':prev,'left':side(a,b,s,t,arrows,'left'),'right':side(a,b,e,u,arrows,'right')}
def export(body,cat,check=True):return {'schema':'step286-atlas-v1','rows':[row(body,p,check) for p in cat],'overlap':overlaps(cat)}
def validate(body,cat,obj,check=True):
 assert obj['schema']=='step286-atlas-v1' and len(cat)==len(obj['rows'])==18
 assert [r['id'] for r in obj['rows']]==[p['id'] for p in cat] and len(set(r['id'] for r in obj['rows']))==18
 # Independent kernel oracle validates core, maximal extensions, tables and boundaries.
 for p,r in zip(cat,obj['rows']):
  a,b=body[p['i']],body[p['j']];s,t=p['start'],p['other_start'];e,u=p['end'],p['other_end'];x,y=a[s:e],b[t:u]
  assert sig(x)==sig(y) and r['core_signature']==sig(x)
  assert all((x[q]==x[z])==(y[q]==y[z]) for q in range(len(x)) for z in range(len(x)))
  assert sorted(set(zip(x,y)))==[tuple(v) for v in r['forward_map']]
  for direction in ('left','right'):
   avail=min(s,t) if direction=='left' else min(len(a)-e,len(b)-u)
   def seg(k):return (a[s-k:e],b[t-k:u]) if direction=='left' else (a[s:e+k],b[t:u+k])
   ks=[k for k in range(avail+1) if sig(seg(k)[0])==sig(seg(k)[1])]
   assert r[direction]['core']['length']==max(ks)
   cn=r[direction]['core']['length']; term=r[direction]['core']['termination'];assert (term['kind']=='boundary')==(cn==avail)
   def fl(k):return (a[s-k:s],b[t-k:t]) if direction=='left' else (a[e:e+k],b[u:u+k])
   rs=[k for k in range(avail+1) if sig(fl(k)[0])==sig(fl(k)[1])]
   assert r[direction]['reset']['length']==max(rs)
   for trow in r[direction]['table']:
    k=min(trow['requested'],avail); f,g=fl(k); h,z=seg(k)
    assert trow['used']==k and trow['clipped']==(k<trow['requested']) and trow['source_signature']==sig(f) and trow['target_signature']==sig(g)
    assert trow['reset_equal']==(sig(f)==sig(g)) and trow['core_compatible']==(sig(h)==sig(z))
  literal=0
  while literal<min(s,t) and a[s-1-literal:s-literal]==b[t-1-literal:t-literal]:literal+=1
  assert r['literal_aligned_preceding_suffix']==literal and r['common_reset_prefix']==first_mismatch(a,b)
  # Also compares all serialized details, including explicit conflicts and literal slices.
  assert r==row(body,p,check)
 assert obj['overlap']==overlaps(cat)
 # Independent interval union and graph reachability check.
 sets=[]; union={name:set() for name in NAMES}
 for p in cat:
  z={(NAMES[p['i']],k) for k in range(p['start'],p['end'])}|{(NAMES[p['j']],k) for k in range(p['other_start'],p['other_end'])};sets.append(z)
  for name,k in z:union[name].add(k)
 assert obj['overlap']['unique_endpoint_coverage']=={name:len(v) for name,v in union.items()}
 assert obj['overlap']['total_unique_endpoint_coverage']==sum(len(v) for v in union.values())
 groups=[{i} for i in range(len(cat))]
 for i,j in itertools.combinations(range(len(cat)),2):
  if sets[i]&sets[j]:
   a=next(g for g in groups if i in g);b=next(g for g in groups if j in g)
   if a is not b:a.update(b);groups.remove(b)
 assert sorted(sorted(cat[i]['id'] for i in g) for g in groups)==sorted(obj['overlap']['components'])
 return True
def finalize(body,cat,path,check=True):
 p=pathlib.Path(path); assert p.exists(); o=json.loads(p.read_bytes()); validate(body,cat,o,check);return o
def compare(a,b):
 assert dump(a)==dump(b)
 return {'byte_identical':True,'rows':len(a['rows'])}
def report(o):
 rows=o['rows']; out=['| ID | bodies and half-open intervals | offset | length | distinct/repeats | literal | core L/R | reset L/R | preceding literal |', '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
 for r in rows:
  (s,e),(t,u)=r['coordinates'];out.append(f"| {r['id']} | {r['bodies'][0]} [{s},{e}) / {r['bodies'][1]} [{t},{u}) | {r['offset']} | {r['length']} | {r['distinct']}/{r['repeat_constraints']} | {r['literal_equalities']} | {r['left']['core']['length']}/{r['right']['core']['length']} | {r['left']['reset']['length']}/{r['right']['reset']['length']} | {r['literal_aligned_preceding_suffix']} |")
 return '\n'.join(out)+'\n'
def pilot():
 start=time.monotonic(); count=0
 for alphabet,limit in [(3,5),(2,8)]:
  for n in range(limit+1):
   seq=list(itertools.product(range(alphabet),repeat=n))
   for a in seq:
    for b in seq:
     m,err=direct(a,b); assert (err is None)==(sig(a)==sig(b));count+=1
 # Explicit conflict types, fresh extension, reset compatibility and empty/boundary.
 assert direct([1,1],[2,3])[1]['source_expected']==2
 assert direct([1,2],[3,3])[1]['target_expected_source']==1
 assert direct([9],[10],[[1,2]])[0]==[[1,2],[9,10]]
 assert side([1,2],[3,4],1,1,[[2,3]],'left')['reset']['compatible_with_core'] is False
 assert side([],[],0,0,[],'left')['reset']['termination']['kind']=='boundary'
 assert direct([1,2,1],[4,5,4])[0]==[[1,4],[2,5]]
 assert direct([4,5,4],[1,2,1])[0]==[[4,1],[5,2]]
 rng=random.Random(286000000); lengths=[98,102,117,101,136,123,118,119,113];assert sum(lengths)==1027
 # Identical periodic structures support nested/overlapping windows; each body is relabelled.
 body=[[((k%7)+11*i)%83 for k in range(n)] for i,n in enumerate(lengths)]
 cat=[]
 for z in range(18):
  i=z%8;j=i+1;s=7*(z%5);t=s+7*((z%3)-1);t=max(t,0);s=t+(s-t);length=28
  p={'id':f'P{z+1:02}','i':i,'j':j,'start':s,'end':s+length,'other_start':t,'other_end':t+length,'offset':t-s,'length':length};cat.append(p)
 obj=export(body,cat,False); validate(body,cat,obj,False)
 d=P/'generated'/'pilot';d.mkdir(parents=True,exist_ok=True)
 save(d/'atlas.json',obj);assert finalize(body,cat,d/'atlas.json',False)==obj
 save(d/'regenerated.json',export(body,cat,False));compare(obj,finalize(body,cat,d/'regenerated.json',False)); (d/'report.md').write_text(report(obj)); assert len((d/'report.md').read_text().splitlines())==20
 relabel=[[(v*2+3)%83 for v in a] for a in body]
 rel=export(relabel,cat,False);validate(relabel,cat,rel,False)
 for a,b in zip(obj['rows'],rel['rows']):
  assert a['core_signature']==b['core_signature'] and a['left']['core']['length']==b['left']['core']['length'] and a['right']['reset']['length']==b['right']['reset']['length']
 changed=[x[:] for x in body]; p=cat[0]; changed[p['j']][p['other_end']]=(changed[p['j']][p['other_end']]+1)%83
 altered=row(changed,cat[0],False); assert altered['right']!=obj['rows'][0]['right']
 try: validate(changed,cat,obj,False)
 except AssertionError: pass
 else: raise AssertionError('context alteration missed')
 # Full-file mutations are rehashed; validation cannot rely on byte hashes alone.
 failures=[]
 for mode in ['omit','duplicate','coordinate','map','signature','truncate','censor_zero','incomplete']:
  bad=json.loads(dump(obj));path=d/(mode+'.json')
  if mode=='omit':bad['rows'].pop()
  if mode=='duplicate':bad['rows'][1]=bad['rows'][0]
  if mode=='coordinate':bad['rows'][0]['coordinates'][0][0]+=1
  if mode=='map':bad['rows'][0]['forward_map'][0][1]+=1
  if mode=='signature':bad['rows'][0]['core_signature'][0]=99
  if mode=='censor_zero':
   ix=next(i for i,r in enumerate(bad['rows']) if r['left']['core']['termination']['kind']=='boundary')
   bad['rows'][ix]['left']['core']['termination']={'kind':'conflict','source':0,'target':0}
  if mode=='incomplete':path.unlink(missing_ok=True)
  elif mode=='truncate':path.write_bytes(dump(bad)[:100])
  else:save(path,bad)
  newhash=sha(path.read_bytes()) if path.exists() else None
  try:finalize(body,cat,path,False)
  except (AssertionError,ValueError,KeyError,IndexError):failures.append({'case':mode,'recomputed_sha256':newhash,'rejected':True})
  else:raise AssertionError('undetected '+mode)
 # Offset symmetry with same core, independently chosen swapped names.
 p=cat[3];q={'id':p['id'],'i':p['i'],'j':p['j'],'start':p['other_start'],'other_start':p['start'],'end':p['other_end'],'other_end':p['end'],'offset':-p['offset'],'length':p['length']}
 swapped=body[:];swapped[p['i']],swapped[p['j']]=body[p['j']],body[p['i']]
 rr=row(swapped,q,False);orig=row(body,p,False);assert rr['offset']==-orig['offset'] and rr['forward_map']==orig['inverse_map']
 elapsed=time.monotonic()-start
 receipt={'status':'PASS','fixture_namespace':286000000,'exhausted_equal_length_pairs':count,'alphabets_and_lengths':{'ternary':'0..5','binary':'0..8'},'carrier_characters':1027,'rows':18,'mutation_rejections':failures,'global_relabel':'PASS','known_context_change':'PASS','offset_swap':'PASS','runtime_seconds':elapsed,'twice_full_route_forecast_seconds':2*elapsed,'delivery_reserve_seconds':1200}
 save(P/'PILOT.json',receipt);return receipt

def main():
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['pilot','target','resume','regen']);args=ap.parse_args();gen=P/'generated';gen.mkdir(exist_ok=True)
 if args.mode=='pilot':print(json.dumps(pilot()));return
 cat=json.loads((P/'CATALOGUE_273.json').read_bytes()); assert len(cat)==18
 if args.mode=='target':
  assert (P/'FREEZE.json').exists() and not (gen/'read_started').exists()
  (gen/'read_started').write_text('one source read started\n')
  raw=(ROOT/'data/derived/messages.json').read_bytes(); (gen/'source_cache.json').write_bytes(raw)
  save(P/'READ_RECEIPT.json',{'source':'data/derived/messages.json','reads':1,'bytes':len(raw),'sha256':sha(raw),'expected':HASH,'matches':sha(raw)==HASH})
  assert sha(raw)==HASH
 else:raw=(gen/'source_cache.json').read_bytes();assert sha(raw)==HASH
 data=json.loads(raw)['messages']; keys=['east1','west1','east2','west2','east3','west3','east4','west4','east5']; body=[data[n]['values'][1:] for n in keys];assert sum(map(len,body))==1027
 # Check earlier-body cuts directly and exported endpoint union.
 cuts=[]
 for j,b in enumerate(body):cuts.append(max([first_mismatch(a,b)['index'] for a in body[:j]] or [0]))
 assert cuts==CUTS
 masks=json.loads((gen/'MASKS_273.json').read_bytes())[0];assert masks['selector']=='full' and [masks['prefix_cuts'][str(i)] for i in range(9)]==CUTS
 for i,n in enumerate(NAMES):
  union=set()
  for p in cat:
   if p['i']==i:union.update(range(p['start'],p['end']))
   if p['j']==i:union.update(range(p['other_start'],p['other_end']))
  assert sorted(union)==masks['original_endpoint_mask'][str(i)]
 obj=export(body,cat)
 for p,r in zip(cat,obj['rows']):
  assert r['right']['core']['length']==0
  assert p['start']==CUTS[p['i']] or p['other_start']==CUTS[p['j']] or r['left']['core']['length']==0
 target=gen/('atlas_sealed.json' if args.mode in ('target','resume') else 'regenerated/atlas.json');target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists();save(target,obj)
 # Seal precedes validation and aggregate report.
 seal={'path':str(target.relative_to(P)),'sha256':sha(target.read_bytes()),'rows':len(obj['rows'])};save(P/('SEAL.json' if args.mode in ('target','resume') else 'REGEN_SEAL.json'),seal)
 finalize(body,cat,target)
 if args.mode=='regen':compare(obj,json.loads((gen/'atlas_sealed.json').read_bytes()));assert target.read_bytes()==(gen/'atlas_sealed.json').read_bytes()
 save(P/('VALIDATION.json' if args.mode in ('target','resume') else 'REGENERATION.json'),{'status':'PASS','18_rows':True,'independent_signature_maximality':True,'catalogue_and_masks':'PASS','byte_identical':args.mode=='regen','source_reads':1 if args.mode=='target' else 0})
 print(json.dumps(seal))
if __name__=='__main__':main()

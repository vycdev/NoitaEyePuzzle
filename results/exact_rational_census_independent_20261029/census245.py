#!/usr/bin/env python3
import collections, fractions, hashlib, itertools, json, os, sys, time
from pathlib import Path
F=fractions.Fraction
ROOT=Path(__file__).resolve().parent
BASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results')
ALLOW=BASE/'exact_rational_scalar_census_20261029/ALLOWLIST.json'
INV=BASE/'canonical_saved_card_census_20261029/COHORT_INVENTORY.json'
WIT=BASE/'canonical_census_fold_redteam_20261029/RANK_WITNESS_201.json'
MASK=(24,24,24,5,9,5,20,20,20)
REF={'flatness':F(159644,1027),'b':F(8096,73),'C6':F('32.5091324'),'S2':F(66)}
TH={'b':F('110.904'),'C6':F('32.5091324'),'S2':F(66)}
def dump(p,x): Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def scalar(s,mask=MASK):
 def hist(xs):
  h=[0]*83
  for x in xs:
   if not isinstance(x,int) or not 0<=x<83: raise ValueError('invalid label')
   h[x]+=1
  return h
 if len(s)!=len(mask): raise ValueError('body/mask mismatch')
 hs=[hist(a[min(len(a),m):]) for a,m in zip(s,mask)]
 full=hist(itertools.chain.from_iterable(s)); ns=[sum(h) for h in hs]; n=sum(ns)
 def flat(h):
  t=sum(h)
  return F(83*sum(x*x for x in h)-t*t,t) if t else None
 combined=[sum(h[a] for h in hs) for a in range(83)]
 dot=sum(sum(x*y for x,y in zip(hs[i],hs[j])) for i in range(len(hs)) for j in range(i+1,len(hs)))
 cross=sum(ns[i]*ns[j] for i in range(len(ns)) for j in range(i+1,len(ns)))
 c=F(2*(83*dot-cross),n) if n else None
 count=op=0
 for a,b in itertools.combinations(s,2):
  d=0; end=min(len(a),len(b))
  while d<end and a[d]==b[d]: d+=1
  if d==0 or d==end: continue
  for t in range(d+1,min(end,d+33)):
   op+=1; count+=a[t]==b[t]
 return {'flatness':flat(full),'b':flat(combined),'C6':c,'S2':F(count),'opportunities':op,'N':sum(full),'masked_N':n,'sum_sq':sum(x*x for x in full),'masked_sum_sq':sum(x*x for x in combined),'pair_dot':dot,'pair_lengths':cross}
def oracle(s,mask=MASK):
 # Direct centered Fraction calculation; deliberately does not share histogram algebra.
 def flat(v):
  n=len(v)
  return sum((F(v.count(i))-F(n,83))**2 for i in range(83))*83/n if n else None
 b=[a[min(len(a),m):] for a,m in zip(s,mask)]; n=sum(map(len,b))
 c=sum((F(a.count(x))-F(len(a),83))*(F(d.count(x))-F(len(d),83)) for a,d in itertools.combinations(b,2) for x in range(83))*F(166,n) if n else None
 ct=op=0
 for i in range(len(s)):
  for j in range(i):
   a,d=s[i],s[j]; lim=min(len(a),len(d)); bad=[k for k in range(lim) if a[k]!=d[k]]
   if not bad or bad[0]==0: continue
   for k in range(1,33):
    t=bad[0]+k
    if t<lim: op+=1;ct+=int(a[t]==d[t])
 return {'flatness':flat(sum(s,[])),'b':flat(sum(b,[])),'C6':c,'S2':F(ct),'opportunities':op}
def encode(x): return None if x is None else [x.numerator,x.denominator]
def unpack(x): return None if x is None else F(*x)
def uid(source,q):
 control=('shuffle' if q.get('control') else 'original') if source=='marathon13' else 'none'
 return '|'.join(map(str,(source,q['stage'],q['id'],control,q['trial'])))
def sources():
 paths=[x['path'] for x in json.load(open(ALLOW)) if x['role'] in ('original saved input','166 exact original saved input') and x['path'].endswith('packets.jsonl')]
 for p in paths:
  name=Path(p).parts[-3].replace('_20261029','')
  yield name,p
def rows():
 for source,path in sources():
  with open(path) as f:
   for line in f:
    q=json.loads(line); yield uid(source,q),q
def table(rows,inventory,complete=True):
 groups=collections.defaultdict(list); seen=set()
 expected={v['cohort']:v for v in inventory}
 for row in rows:
  k=row['uid']; cohort=k.rsplit('|',1)[0]
  if k in seen or cohort not in expected or int(k.rsplit('|',1)[1]) not in expected[cohort]['trials']: raise ValueError('bad identity '+k)
  seen.add(k);groups[cohort].append(row)
 if complete:
  for k,v in expected.items():
   if {int(r['uid'].rsplit('|',1)[1]) for r in groups[k]}!=set(v['trials']): raise ValueError('missing identity '+k)
 out={}
 for cohort,rr in groups.items():
  agg={}
  for mode,refs in [('mathematical',REF),('threshold',TH)]:
   agg[mode]={}
   for field,ref in refs.items():
    vals=sorted(unpack(r[field]) for r in rr if r[field] is not None); n=len(vals)
    lo=sum(v<ref for v in vals);eq=sum(v==ref for v in vals);hi=n-lo-eq
    agg[mode][field]={'reference':encode(ref),'n':n,'lower':lo,'equal':eq,'upper':hi,'lower_numerator':1+lo+eq,'upper_numerator':1+hi+eq,'denominator':n+1,'endpoints':[encode(vals[(n+39)//40-1]),encode(vals[(39*n+39)//40-1])] if n else None,'sorted':[encode(v) for v in vals]}
  corners=sum(unpack(r['b'])>=TH['b'] and unpack(r['S2'])<=TH['S2'] for r in rr)
  triples=sum(unpack(r['b'])>=TH['b'] and unpack(r['S2'])<=TH['S2'] and unpack(r['C6'])>=TH['C6'] for r in rr)
  out[cohort]={'n':len(rr),'corner':corners,'triple':triples,'ranks':agg}
 return out
def export(uid,q):
 v=scalar(q['S']); return {'uid':uid,'language':q['language'],'book':q['book'],'key_hash':q.get('key_hash'),'source_hash':q.get('source_hash'),**{k:encode(x) if isinstance(x,F) else x for k,x in v.items()}}
def verify_row(r,q):
 z=oracle(q['S'])
 for k,x in z.items():
  actual=unpack(r[k]) if k!='opportunities' else r[k]
  if actual!=x: raise ValueError('scalar discrepancy '+r['uid']+' '+k)
def fixtures():
 samples=[([[],[]],(0,0)), ([[0],[0,1]],(0,0)), ([[0,1,2,3],[0,2,2,4]],(0,0)), ([[0,1,2,3],[0,2,4,4]],(0,0)), ([[1,1,1],[1,1,1]],(0,0)), ([[1],[2]],(9,9))]
 for seq in itertools.product(range(2),repeat=5): samples.append(([list(seq[:3]),list(seq[3:])],(0,1)))
 for s,m in samples:
  a=scalar(s,m);b=oracle(s,m)
  assert all(a[k]==v for k,v in b.items())
  renamed=[[82-x for x in body] for body in s]; z=scalar(renamed,m); assert all(a[k]==z[k] for k in ['flatness','b','C6','S2','opportunities'])
 assert scalar(samples[2][0],(0,0))['S2']==1 and scalar(samples[3][0],(0,0))['S2']==0
 assert scalar([[],[]],(0,0))['flatness'] is None
 # Exact inclusive tie and +/- one-unit numerators.
 for n in (-1,0,1): assert (F(8096*3+n,73*3)>REF['b'])==(n>0)
 return len(samples)
def main():
 cmd=sys.argv[1]; inv=json.load(open(INV)); witness={w['uid'] for w in json.load(open(WIT))['witnesses']}; pilot={v['cohort']+'|'+str(t) for v in inv for t in sorted(v['trials'])[:2]}|witness
 if cmd=='pilot':
  start=time.monotonic(); n=fixtures(); out=[]
  for id,q in rows():
   if id in pilot:
    r=export(id,q); verify_row(r,q);out.append(r)
  assert {r['uid'] for r in out}==pilot
  t=table(out,inv,False); assert len(t)==19
  # Faults enter production aggregator, including missing membership and duplicate IDs.
  for bad in [out+[out[0]], [{**out[0],'uid':'wrong|0'}]+out[1:]]:
   try:table(bad,inv,False);raise AssertionError('fault accepted')
   except ValueError:pass
  try:table(out,inv,True);raise AssertionError('missing accepted')
  except ValueError:pass
  sec=time.monotonic()-start
  dump(ROOT/'PILOT.json',{'fixture_cases':n,'uids':sorted(pilot),'rows':len(out),'cohorts':len(t),'seconds':sec,'conservative_seconds':sec*3200/len(out)*3+1200})
  print('pilot',len(out),sec,'forecast',sec*3200/len(out)*3+1200)
 elif cmd=='census':
  out=[]; inventory={v['cohort']:v for v in inv}; seen=set(); metadata=collections.defaultdict(lambda:[collections.Counter(),collections.Counter()])
  for id,q in rows():
   out.append(export(id,q)); cohort=id.rsplit('|',1)[0];metadata[cohort][0][q['language']]+=1;metadata[cohort][1][str(q['book']['id'])]+=1
  t=table(out,inv)
  for c,v in inventory.items():
   assert dict(metadata[c][0])==v['languages'] and dict(metadata[c][1])==v['books'],c
  dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=False)
  with open(dest/'ROWS.jsonl','w') as f:
   for r in out:f.write(json.dumps(r,sort_keys=True)+'\n')
  dump(dest/'TABLES.json',t);print('census',len(out),len(t),'corners',sum(x['corner'] for x in t.values()),'triples',sum(x['triple'] for x in t.values()))
 elif cmd=='verify':
  dest=Path(sys.argv[2]); saved={x['uid']:x for x in map(json.loads,open(dest/'ROWS.jsonl'))}; count=0
  for id,q in rows():
   verify_row(saved.pop(id),q);count+=1
  assert not saved
  print('independent direct arithmetic verified',count)
 else:raise ValueError(cmd)
if __name__=='__main__':main()

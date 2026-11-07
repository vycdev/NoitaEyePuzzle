"""Literal structural witnesses. Failed construction is CAP, never rejection."""
from m102_1181_models import *
from m102_1181_measure import measures,contract

def construct(name,seed,seconds=25,output=None):
 tick=time.monotonic();r=random.Random(seed);key=key_draw(name,seed);books=read(R/'SOURCES1181.json')['books'];book=books[seed%len(books)]['book'];text=(G/f'books/PG{book}.txt').read_text();cc,neq=union_geometry();roots=sorted(set(sum(cc,[])));trials=0;best=None;failed=collections.Counter()
 neighbors={x:set() for x in roots}
 for x,y in [*neq,*[(x,y) for row in cc for x,y in zip(row,row[1:]) if x!=y]]:neighbors[x].add(y);neighbors[y].add(x)
 counts=collections.Counter(text);weights=[.8/27+.2*counts[ABC[a]]/len(text) for a in range(27)]
 assignment_order=sorted(roots,key=lambda x:(-len(neighbors[x]),x))
 while time.monotonic()-tick<seconds:
  trials+=1;v={}
  for x in assignment_order:
   forbidden={v[y] for y in neighbors[x] if y in v};allowed=[a for a in range(27) if a not in forbidden]
   if not allowed:break
   v[x]=r.choices(allowed,weights=[weights[a] for a in allowed],k=1)[0]
  if len(v)!=len(roots):failed['root_coloring']+=1;continue
  pt=[[v[x] for x in row] for row in cc];ct=encode(name,key,pt)
  if any(a==b for row in ct for a,b in zip(row,row[1:])):failed['cipher_doubles']+=1;continue
  if any(next((t for t,(a,z) in enumerate(zip(ct[i],ct[j])) if a!=z),min(L[i],L[j]))!=f for i,j,f in TREE):continue
  if [a==b for a,b in zip(ct[0][:49],ct[1][:49])]!=MASK:continue
  c=collections.Counter(sum(ct,[]));N=1027;p=83/N*sum(v*v for v in c.values())-N
  if len(c)!=83 or max(c.values())>35 or p>180:failed['support_or_flatness']+=1;continue
  ms,details=measures(ct);checks=contract(ms)
  if not all(checks[k] for k in ('lengths','forks','mask49','all83','no_doubles','flat')):continue
  obj=dict(name=name,seed=seed,book=book,source='0.8 uniform+0.2 fresh-book empirical character weights on source-root colorings, no adjacent equal source letters; structural plants, not continuous prose',key=key,plaintext=pt,ciphertext=ct,metrics=ms,trials=trials)
  if output:write(output,obj)
  return dict(verdict='WITNESS',seconds=time.monotonic()-tick,trials=trials,metrics=ms,artifact=pin(output) if output else None),obj
 return dict(verdict='CAP',seconds=time.monotonic()-tick,trials=trials,failures=dict(failed),scope='A bounded positive builder did not find a witness; no grammar UNSAT proof or model rejection.'),None

def stage1():
 clock('stage1_A1_start');rows=[]
 for j,name in enumerate(DESIGNS):
  spec=G/f'inputs/a1v2_{name}.json';out=G/f'outputs/a1v2_{name}.json';write(spec,dict(name=name,seed=1181120000+j,seconds=40,output=str(G/f'answers/a1v2_{name}.json')))
  cr=child('scripts/m102_1181_admission_v2.py',['one',spec,out],48,'a1_'+name)
  row=read(out) if out.exists() else dict(verdict='CAP',reason=cr['reason']);rows.append(dict(name=name,**row));write(R/'A1V2_1181.json',rows)
 clock('stage1_A1_complete');checkpoint('stage1 fourteen exact admission witness attempts')

def stage2():
 clock('stage2_A2_start');a1=read(R/'A1_FINAL1181.json');rows=[]
 for j,ad in enumerate(a1):
  if ad['verdict']!='WITNESS':continue
  name=ad['name'];out=G/f'outputs/a2_{name}.json';cr=child('scripts/m102_1181_admission_v2.py',['pairs',name,out],150,'a2_'+name)
  row=read(out) if out.exists() else dict(verdict='CAP',reason=cr['reason']);rows.append(dict(name=name,**row));write(R/'A2_1181.json',rows)
 clock('stage2_A2_complete')

def pairs(name,out):
 pairs=[]
 for i in range(8):
  seed=1181110000+100*DESIGNS.index(name)+i;rp=G/f'answers/a2_{name}_{i}.json';res,obj=construct(name,seed,seconds=15,output=rp)
  if obj is None:pairs.append(dict(seed=seed,status='CAP',source_result=res));continue
  pos=obj['metrics'];negct=encode(name,obj['key'],obj['plaintext'],commuting=True);neg,details=measures(negct)
  # Literal copied blocks survive conjugation into commuting output charts.
  raw=raw_encode(name,obj['key'],obj['plaintext']);assert all(raw[i][s:s+n]==raw[j][u:u+n] for i,s,j,u,n in COPIES)
  good=pos['S_core']>0 and pos['S_core']>neg['S_core']
  pairs.append(dict(seed=seed,status='COMPLETE',positive=pos,null=neg,matched_same_source_key=True,planted_raw_copy_pairs_preserved=18,pass_pair=good,plant=pin(rp)))
  write(out,dict(pairs=pairs,passing=sum(x.get('pass_pair',False) for x in pairs),verdict='IN_PROGRESS'))
 passed=sum(x.get('pass_pair',False) for x in pairs);write(out,dict(pairs=pairs,passing=passed,verdict='PASS' if passed>=6 else 'FAIL' if all(x['status']=='COMPLETE' for x in pairs) else 'CAP',rule='>=6/8 S_core>0 and strictly greater than matched commuting-chart null; frozen COPYCORE1169'))

if __name__=='__main__':
 if sys.argv[1]=='one':
  res,obj=construct(**read(sys.argv[2]));write(sys.argv[3],res)
 elif sys.argv[1]=='pairs':pairs(sys.argv[2],sys.argv[3])
 elif sys.argv[1]=='stage1':stage1()
 else:stage2()

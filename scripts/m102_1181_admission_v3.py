"""Constraint-guided positive source builder, same explicit coloring grammar.

This searches for physical fact witnesses, not plaintext or key recovery. It
never selects by COPYCORE, language score or decoder result. No failed search
is an UNSAT certificate. All emitted witnesses are checked by both detectors.
"""
from m102_1181_admission_v2 import *
import m102_1181_admission_v2 as v2

def construct(name,seed,seconds=25,output=None):
 if name in PORT:return v2.construct(name,seed,seconds,output)
 tick=time.monotonic();r=random.Random(seed);key=key_draw(name,seed);books=read(R/'SOURCES1181.json')['books'];book=books[seed%len(books)]['book'];text=(G/f'books/PG{book}.txt').read_text();cc,neq=union_geometry();roots=sorted(set(sum(cc,[])));neighbors={x:set() for x in roots}
 for x,y in [*neq,*[(x,y) for row in cc for x,y in zip(row,row[1:]) if x!=y]]:neighbors[x].add(y);neighbors[y].add(x)
 order=sorted(roots,key=lambda x:(-len(neighbors[x]),x));counts=collections.Counter(text);weights=[.8/27+.2*counts[ABC[a]]/len(text) for a in range(27)];calls=0;moves=0;restarts=0
 def evaluate(v):
  nonlocal calls
  calls+=1;pt=[[v[x] for x in row] for row in cc];ct=encode(name,key,pt);bad=[]
  for b,row in enumerate(ct):
   bad.extend(cc[b][t] for t in range(1,len(row)) if row[t]==row[t-1])
  score=len(bad)
  for i,j,f in TREE:
   ff=next((t for t,(a,z) in enumerate(zip(ct[i],ct[j])) if a!=z),min(L[i],L[j]))
   if ff!=f:score+=5;bad.append(cc[i][f])
  for t,e in enumerate(MASK):
   if (ct[0][t]==ct[1][t])!=e:score+=5;bad.append(cc[1][t])
  c=collections.Counter(sum(ct,[]));chi=83/1027*sum(x*x for x in c.values())-1027
  score+=3*(83-len(c))+max(0,chi-180)/20+max(0,max(c.values())-35)
  if not bad:
   popular={g for g,n in c.items() if n>=max(c.values())-1};bad=[cc[b][t] for b,row in enumerate(ct) for t,g in enumerate(row) if g in popular]
  return score,bad,pt,ct
 v=None;current=None;since=0
 while time.monotonic()-tick<seconds:
  if v is None or since>=500:
   restarts+=1;v={};since=0
   for x in order:
    allowed=[a for a in range(27) if a not in {v[y] for y in neighbors[x] if y in v}]
    if not allowed:break
    v[x]=r.choices(allowed,weights=[weights[a] for a in allowed],k=1)[0]
   if len(v)!=len(roots):v=None;continue
   current=evaluate(v)
  if current[0]<1e-9:
   ms,details=measures(current[3]);checks=contract(ms)
   assert all(checks[k] for k in ('lengths','forks','mask49','all83','no_doubles','flat'))
   obj=dict(name=name,seed=seed,book=book,source='same0.8uniform+0.2fresh-book proper root-coloring grammar; constraint-guided positive physical-witness search',key=key,plaintext=current[2],ciphertext=current[3],metrics=ms,source_search=dict(evaluations=calls,moves=moves,restarts=restarts))
   if output:write(output,obj)
   return dict(verdict='WITNESS',seconds=time.monotonic()-tick,trials=calls,moves=moves,restarts=restarts,metrics=ms,artifact=pin(output) if output else None),obj
  x=r.choice(current[1] if r.random()<.9 else roots);old=v[x];allowed=[a for a in range(27) if a!=old and a not in {v[y] for y in neighbors[x]}]
  if not allowed:since+=1;continue
  a=r.choices(allowed,weights=[weights[z] for z in allowed],k=1)[0];v[x]=a;trial=evaluate(v);temperature=.15+.8*(1-(since%100)/100)
  if trial[0]<=current[0] or r.random()<math.exp(max(-100,(current[0]-trial[0])/temperature)):current=trial;moves+=1
  else:v[x]=old
  since+=1
 return dict(verdict='CAP',seconds=time.monotonic()-tick,trials=calls,moves=moves,restarts=restarts,remaining_violation_score=None if current is None else current[0],scope='Positive physical-source witness search capped; never an UNSAT proof or copy-score selection.'),None

def final_stage1():
 clock('stage1_constraint_builder_start');old=read(R/'A1_FINAL1181.json');rows=[]
 for j,row in enumerate(old):
  if row['verdict']=='WITNESS':rows.append(row);continue
  name=row['name'];spec=G/f'inputs/a1v3_{name}.json';out=G/f'outputs/a1v3_{name}.json';write(spec,dict(name=name,seed=1181140000+j,seconds=35,output=str(G/f'answers/a1v3_{name}.json')))
  cr=child('scripts/m102_1181_admission_v3.py',['one',spec,out],43,'a1v3_'+name);rr=read(out) if out.exists() else dict(verdict='CAP',reason=cr['reason']);rows.append(dict(name=name,**rr,initial_verdict=row['initial_verdict'],v2_verdict=row['v2_verdict']));write(R/'A1V3_1181.json',rows)
 write(R/'A1_FINAL1181.json',rows);clock('stage1_final_complete',counts=dict(collections.Counter(x['verdict'] for x in rows)));checkpoint('stage1 final constraint-built physical witnesses')

def pairs3(name,out):
 pairs=[]
 for i in range(8):
  seed=1181110000+100*DESIGNS.index(name)+i;rp=G/f'answers/a2_{name}_{i}.json';res,obj=construct(name,seed,seconds=15,output=rp)
  if obj is None:pairs.append(dict(seed=seed,status='CAP',source_result=res));continue
  pos=obj['metrics'];negct=encode(name,obj['key'],obj['plaintext'],commuting=True);neg,details=measures(negct);raw=raw_encode(name,obj['key'],obj['plaintext']);assert all(raw[i][s:s+n]==raw[j][u:u+n] for i,s,j,u,n in COPIES)
  pairs.append(dict(seed=seed,status='COMPLETE',positive=pos,null=neg,matched_same_source_key=True,planted_raw_copy_pairs_preserved=18,pass_pair=pos['S_core']>0 and pos['S_core']>neg['S_core'],plant=pin(rp)))
  write(out,dict(pairs=pairs,passing=sum(x.get('pass_pair',False) for x in pairs),verdict='IN_PROGRESS'))
 passed=sum(x.get('pass_pair',False) for x in pairs);write(out,dict(pairs=pairs,passing=passed,verdict='PASS' if passed>=6 else 'FAIL' if all(x['status']=='COMPLETE' for x in pairs) else 'CAP',rule='Frozen COPYCORE1169; source selection never uses score'))

def stage2a2():
 clock('stage2_A2_start');rows=[]
 for ad in read(R/'A1_FINAL1181.json'):
  if ad['verdict']!='WITNESS':continue
  name=ad['name'];out=G/f'outputs/a2_{name}.json';cr=child('scripts/m102_1181_admission_v3.py',['pairs',name,out],150,'a2_'+name);row=read(out) if out.exists() else dict(verdict='CAP',reason=cr['reason']);rows.append(dict(name=name,**row));write(R/'A2_1181.json',rows)
 clock('stage2_A2_complete')
if __name__=='__main__':
 if sys.argv[1]=='one':res,obj=construct(**read(sys.argv[2]));write(sys.argv[3],res)
 elif sys.argv[1]=='pairs':pairs3(sys.argv[2],sys.argv[3])
 elif sys.argv[1]=='stage1':final_stage1()
 else:stage2a2()

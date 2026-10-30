import json,time,os
from pathlib import Path
P=Path(__file__).parent;G=P/'generated'; dst=G/'independent_rebuild';dst.mkdir(exist_ok=False)
tables=json.loads((G/'physical_tables.json').read_text());expected=json.loads((P/'COVARIANCE.json').read_text()); matching=json.loads((P/'MATCHING.json').read_text());out={};start=time.monotonic()
for n in (5,7,9,11):
 rows=json.loads((G/f'matching{n}.json').read_text());X=set(range(0,n-1,2));counts={'total':len(rows),'rail':0,'bridge':0,'unsafe':0};seen=set()
 for row in rows:
  t=row['t'];assert sorted(t)==list(range(n)) and all(t[t[i]]==i for i in range(n)) and sum(t[i]!=i for i in range(n))==n-1
  assert tuple(t) not in seen;seen.add(tuple(t)); deck=[(t[i]+1)%n for i in range(n)];physical=all(deck.index(r) not in X for r in X)
  edges=[(i,t[i]) for i in range(n) if i<t[i] and ((i in X)!=(t[i] in X))]
  cls='rail' if not edges else 'bridge' if len(edges)==1 and n-2 in edges[0] else 'unsafe'
  assert physical==(cls!='unsafe') and row['class']==cls;counts[cls]+=1
 assert counts==matching[str(n)]
def step(loc,q,c,ops,m):
 s=2*((c+sum(v+1 for v in q if v>=0))%m);v=loc.index(s);b=q[0] if q else c;inv=ops[b if b>=0 else 2]
 return [inv[p] for p in loc],q[1:]+(c,) if q else (),v
for key,r in tables.items():
 n=int(key.split('/')[0]);bank=r['bank'];ops=[]
 for i,pull in enumerate(r['pull_tables']):
  assert sorted(pull)==list(range(n));t=r['tapes'][i] if i<2 else list(range(n));assert pull==[(t[j]+1)%n for j in range(n)] and all(pull[j] not in bank for j in bank)
  inv=[0]*n
  for j,x in enumerate(pull):inv[x]=j
  ops.append(inv)
 for d in (0,2,3):
  paths=json.loads((G/f'paths{d}.json').read_text());summ={};blank=(-1,)*d;cache={}
  def state(prefix):
   k=tuple(prefix)
   if k not in cache:
    loc=list(range(n));q=blank
    for c in prefix:loc,q,_=step(loc,q,c,ops,n//2)
    cache[k]=(loc,q)
   return cache[k]
  for mode in ('A','B'):
   z=dict(paths=0,ticks=0,bank_entries=0,presettle_ticks=0,presettle_selected_equal=0,violations=0,first_applicable_index=d)
   for u,v,word in paths[mode]:
    if mode=='A':a=list(range(n));b=list(range(n));q=tuple(u);h=tuple(v)
    else:a,q=state(u);b,h=state(v)
    for i,c in enumerate(word):
     if i==d:sigma=[b.index(a[j]) for j in range(n)]
     if i>=d:
      z['ticks']+=1
      for pos in bank:z['bank_entries']+=1;z['violations']+=int(sigma[a.index(pos)]!=b.index(pos))
     a,q,x=step(a,q,c,ops,n//2);b,h,y=step(b,h,c,ops,n//2)
     if i<d:z['presettle_ticks']+=1;z['presettle_selected_equal']+=int(x==y)
     else:assert sigma[x]==y
    z['paths']+=1
   summ[mode]=z
  k=f'{key}/{d}';assert summ==expected[k];out[k]=summ;print(k,flush=True)
assert json.dumps(out,sort_keys=True)==json.dumps(expected,sort_keys=True)
(dst/'COVARIANCE.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
(P/'REBUILD.json').write_text(json.dumps({'matching':'PASS','covariance':'PASS','cells':len(out),'storage':'generated/independent_rebuild','seconds':time.monotonic()-start},sort_keys=True,indent=2)+'\n')

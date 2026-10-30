import itertools as it,json,time
from pathlib import Path
P=Path(__file__).parent
raw=json.loads((P/'TAPES.json').read_text()); expected=json.loads((P/'COVARIANCE.json').read_text()); matched=json.loads((P/'MATCHING.json').read_text())
for n in (5,7,9,11):
 rows=json.loads((P/'generated'/f'matching{n}.json').read_text()); X=set(range(0,n-1,2)); counts={'total':len(rows),'rail':0,'bridge':0,'unsafe':0}; seen=set()
 for row in rows:
  t=row['t'];assert sorted(t)==list(range(n)) and all(t[t[i]]==i for i in range(n));assert sum(t[i]!=i for i in range(n))==n-1
  assert tuple(t) not in seen;seen.add(tuple(t))
  # Card locations are recovered by searching the physical post-update deck.
  deck=[(t[i]+1)%n for i in range(n)]; physical=all(deck.index(r) not in X for r in X)
  edges=[(i,t[i]) for i in range(n) if i<t[i] and ((i in X)!=(t[i] in X))]
  cls='rail' if not edges else 'bridge' if len(edges)==1 and n-2 in edges[0] else 'unsafe'
  assert row['class']==cls and physical==(cls!='unsafe');counts[cls]+=1
 assert counts==matched[str(n)]

def prep(n,tapes):
 out=[]
 for t in tapes+[list(range(n))]:
  inv=[0]*n
  for i in range(n):inv[(t[i]+1)%n]=i
  out.append(inv)
 return out

def run(loc,q,c,ops,m):
 site=2*((c+sum(v+1 for v in q if v>=0))%m); val=loc.index(site)
 b=q[0] if q else c; inv=ops[b if b>=0 else 2]
 return [inv[p] for p in loc],q[1:]+(c,) if q else (),val

def panel(n,d,tapes,bank,kind):
 ops=prep(n,tapes); identity=list(range(n));blank=(-1,)*d
 if kind=='A':
  contexts=list(it.product((-1,0,1),repeat=d)); pairs=[(identity,q,identity,h) for q in contexts for h in contexts];lengths=[d+3]
 else:
  states=[]
  for l in range(3):
   for word in it.product((0,1),repeat=l):
    p=identity;q=blank
    for c in word:p,q,_=run(p,q,c,ops,n//2)
    states.append((p,q))
  pairs=[(p,q,r,h) for p,q in states for r,h in states];lengths=range(9)
 z=dict(paths=0,ticks=0,bank_entries=0,presettle_ticks=0,presettle_selected_equal=0,violations=0,first_applicable_index=d)
 for la,qa,lb,qb in pairs:
  for length in lengths:
   if length<d+1:continue
   for word in it.product((0,1),repeat=length):
    a=la;q=qa;b=lb;h=qb
    for i,c in enumerate(word):
     if i==d: sigma=[b.index(a[v]) for v in range(n)]
     if i>=d:
      z['ticks']+=1
      for pos in bank:
       z['bank_entries']+=1;z['violations']+=int(sigma[a.index(pos)]!=b.index(pos))
     a,q,va=run(a,q,c,ops,n//2);b,h,vb=run(b,h,c,ops,n//2)
     if i<d:z['presettle_ticks']+=1;z['presettle_selected_equal']+=int(va==vb)
     else:assert sigma[va]==vb
    z['paths']+=1
 return z
out={};start=time.monotonic()
for key,rec in raw.items():
 n=int(key.split('/')[0]);bank=rec['bank'];tapes=rec['tapes']
 for t in tapes:
  assert sorted(t)==list(range(n)) and all(t[t[i]]==i for i in range(n))
  assert all((t[i]+1)%n not in bank for i in bank)
 for d in (0,2,3):
  k=f'{key}/{d}';out[k]={mode:panel(n,d,tapes,bank,mode) for mode in ('A','B')};assert out[k]==expected[k];print(k,flush=True)
assert json.dumps(out,sort_keys=True)==json.dumps(expected,sort_keys=True)
(P/'REBUILD.json').write_text(json.dumps({'matching':'PASS','covariance':'PASS','cells':len(out),'seconds':time.monotonic()-start},sort_keys=True,indent=2)+'\n')

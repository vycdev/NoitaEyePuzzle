import json,hashlib,itertools,collections,math,statistics
from pathlib import Path
from physical import Machine

def key(r):return (r['id'],r['trial'],r['control'],r['language'])
def validate_rows(rows,expected):
 seen={}
 for r in rows:
  if not isinstance(r,dict) or not all(k in r for k in ('id','trial','control','language','observed','early','opportunities')) or not all(type(r[k])==int and r[k]>=0 for k in ('observed','early','opportunities')):raise ValueError('corrupt scientific row')
  k=key(r)
  if k in seen:raise ValueError('duplicate scientific row')
  seen[k]=r
 if set(seen)!=set(expected):raise ValueError('missing or unexpected scientific row')
 return seen

def compare(rows,historical):
 ours=validate_rows(rows,[key(x) for x in rows]); hist={}
 for h in historical:
  k=key(h)
  if k in hist:raise ValueError('duplicate historical row')
  hist[k]=h
 missing=set(ours)-set(hist)
 if missing:raise ValueError('missing historical row')
 dif=[]
 for k,x in ours.items():
  h=hist[k]
  if not isinstance(h.get('S2'),int) or not isinstance(h.get('eligible'),list):raise ValueError('corrupt historical row')
  early=sum(1 for r in h['eligible'] if r['relation'] is not None and r['lag']<=8)
  for field,a,b in [('observed',x['observed'],h['S2']),('early',x['early'],early),('opportunities',x['opportunities'],len(h['eligible']))]:
   if a!=b:dif.append(dict(key=k,field=field,ours=a,historical=b))
 return dif

def finalize(files):
 out=[]
 for p in files:
  b=Path(p).read_bytes();out.append(dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
 return out

def rehearsal(g):
 g=Path(g);g.mkdir(exist_ok=True,parents=True)
 rows=[dict(id='fixture',trial=1,control=False,language='en',observed=1,early=1,opportunities=2)]
 h=[dict(id='fixture',trial=1,control=False,language='en',S2=1,eligible=[dict(relation='R3',lag=1),dict(relation=None,lag=2)])]
 p=g/'synthetic_rows.json';p.write_text(json.dumps(rows));loaded=json.loads(p.read_text());assert compare(loaded,h)==[];assert finalize([p])[0]['bytes']>0
 checks={}
 for label,r in [('missing',[]),('duplicate',rows+rows),('corrupt',[dict(rows[0],observed='bad')])]:
  try:validate_rows(r,[key(rows[0])]);checks[label]=False
  except ValueError:checks[label]=True
 assert all(checks.values())
 changed=[dict(h[0],S2=2)];assert len(compare(rows,changed))==1
 return dict(valid=True,missing_duplicate_corrupt=checks,deliberate_scientific_mismatch_detected=True,closed_file_finalizer=True)

def independent(q,record_map=None):
 k=q['key'];A=len(k['read']);pi=k.get('pi',list(range(A)));m=Machine(k);states=[];reads=[];cipher=[]
 for i,seq in enumerate(q['pt']):
  loc=[0]*83
  for s,c in enumerate(k['deck']):loc[c]=s
  h=[A]*k['H'];ds=[];rs=[];out=[]
  for t,a in enumerate(seq):
   c=q['S'][i][t];pos=loc[c];decoded=next(x for x in range(A) if k['read'][pi[x]]==pos);assert decoded==a
   r=k['read'][pi[a]];assert loc[c]==r
   deck=[0]*83
   for label,site in enumerate(loc):deck[site]=label
   ds.append(deck);rs.append(r);out.append(c)
   U=m.action(h,pi[a]);inverse=[0]*83
   for x,y in enumerate(U):inverse[y]=x
   loc=[inverse[x] for x in loc];h=h[1:]+[pi[a]]
  states.append(ds);reads.append(rs);cipher.append(out)
 assert cipher==q['S'];total=early=op=0
 for i,j in itertools.combinations(range(9),2):
  end=min(len(cipher[i]),len(cipher[j]));d=next((t for t in range(end) if cipher[i][t]!=cipher[j][t]),end)
  if not 0<d<end:continue
  for t in range(d+1,min(end,d+33)):
   inv=[0]*83
   for site,label in enumerate(states[i][t]):inv[label]=site
   delta=[inv[label] for label in states[j][t]];ri=reads[i][t];rj=reads[j][t];ret=int(delta[rj]==ri);F=sum(a==b for a,b in enumerate(delta));op+=1;total+=ret;early+=ret*(t-d<=8)
   if record_map is not None:
    z=record_map[(i,j,t)];assert (z['ri'],z['rj'],z['F'],z['ret'],z['lag'],z['delta'])==(ri,rj,F,ret,t-d,delta)
 assert total==q['values']['S2']
 return dict(opportunities=op,observed=total,early=early,characters=sum(map(len,q['pt'])))

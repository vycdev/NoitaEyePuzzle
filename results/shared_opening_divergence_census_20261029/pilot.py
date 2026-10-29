#!/usr/bin/env python3
"""Step 333: authenticated export and a limited, explicitly unsealed pilot."""
import collections, hashlib, itertools, json, pathlib, time
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/lf_family_joint_card_20261029')
O=pathlib.Path(__file__).resolve().parent
G=O/'generated'; G.mkdir(exist_ok=True)
def pin(path):
 b=path.read_bytes(); return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dumps(x): return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def direct(a,b):
 n=min(len(a),len(b)); eq=[a[i]==b[i] for i in range(n)]; d=next((i for i,x in enumerate(eq) if not x),n)
 runs=[]
 if d<n:
  start=d
  for t in range(d+1,n+1):
   if t==n or eq[t]!=eq[start]:
    runs.append([int(eq[start]),start,t,start==d and d==0,t==n]); start=t
 return d,runs
def changes(a,b):
 n=min(len(a),len(b)); d=0
 while d<n and a[d]==b[d]: d+=1
 if d==n:return d,[]
 breaks=[d]+[t for t in range(d+1,n) if (a[t]==b[t])!=(a[t-1]==b[t-1])]+[n]
 return d,[[int(a[x]==b[x]),x,y,x==d and d==0,y==n] for x,y in zip(breaks,breaks[1:])]
def check_masks():
 count=0
 for n in range(13):
  for bits in itertools.product((0,1),repeat=n):
   a=[0]*n;b=[1-x for x in bits]
   assert direct(a,b)==changes(a,b);count+=1
 return count
def codec(k,seq,decode):
 n=len(k['deck']); R=k['read']; A=len(R)
 def inv(p):
  q=[0]*len(p)
  for i,v in enumerate(p):q[v]=i
  return q
 loc=inv(k['deck']); U=[inv(u) for u in k['actions']]; spare=min(set(range(n))-set(R)); last=-1;h=[0]*k.get('H',0);out=[]
 for v in seq:
  sites=R[:] if not k['id'].startswith('LF') else [R[(sum(x*c for x,c in zip(h,k['coeff']))-a)%A] for a in range(A)]
  pos=loc[:]
  if last>=0 and loc[last] in sites:
   other=loc.index(spare);pos[last],pos[other]=spare,loc[last]
  a=sites.index(pos[v]) if decode else v;c=v if decode else pos.index(sites[a])
  assert c!=last
  out.append(a if decode else c);last=c;loc=[U[a][p] for p in loc]
  if k['id'].startswith('LF'):h=h[1:]+[a]
 return out
def nullcheck(parent,q):
 S=parent['S']; T=q['S']; perm=q['null_receipt']['P']; assert sorted(perm)==list(range(83))
 for i,(s,t) in enumerate(zip(S,T)):
  assert collections.Counter(s)==collections.Counter(t)
  assert all(t[j]!=t[j-1] for j in range(1,len(t)))
  assert s[:[24,24,24,5,9,5,20,20,20][i]+1]==t[:[24,24,24,5,9,5,20,20,20][i]+1]
 for h in parent['H']:
  for body,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert all(T[body][j]==perm[S[body][j]] for j in range(start,start+h['length']))
def main():
 start=time.monotonic(); source=P/'generated/main_packets.jsonl'; assert pin(source)=={'bytes':25827461,'sha256':'1b948117db9c076463287c7f39e9772791aedeafd18d3d5fcdd5407d95e32edb'}
 protocol=json.loads((P/'MAIN_PROTOCOL.json').read_text()); trials=protocol['trials']; arms=protocol['arms']; expected={(t,a+s) for t in trials for a in arms for s in ('','_NULL')}; rows={}
 with source.open() as f:
  for line in f:
   q=json.loads(line); k=(q['trial'],q['id']); assert k in expected and k not in rows; assert q['stage']=='main' and len(q['S'])==9
   assert all(all(type(x)==int and 0<=x<83 for x in body) for body in q['S'])
   assert q['control']==q['id'].endswith('_NULL'); rows[k]=q
 assert rows.keys()==expected
 for t in trials:
  ref=rows[t,arms[0]]; lengths=list(map(len,ref['S']))
  for a in arms:
   p=rows[t,a]; q=rows[t,a+'_NULL']; assert q['parent_id']==a and list(map(len,p['S']))==list(map(len,q['S']))==lengths
   assert p['language']==q['language']==ref['language'] and p['book']==q['book']==ref['book']
 with (G/'ciphertext.jsonl').open('w') as f:
  for t in trials:
   for a in arms:
    for s in ('','_NULL'):
     q=rows[t,a+s];f.write(dumps({k:q[k] for k in ('trial','id','language','book','S')}))
 with (G/'validator_metadata.jsonl').open('w') as f:
  for t in trials:
   for a in arms:
    for s in ('','_NULL'):
     q=rows[t,a+s]; f.write(dumps({k:v for k,v in q.items() if k not in ('S','delta_trace','four_unequal_support')}))
 # Reload the real ciphertext export before the fixed four-group pilot.
 exp=[json.loads(x) for x in (G/'ciphertext.jsonl').open()]; assert len(exp)==1024
 masks=check_masks(); tests={}; cases={'first':[0,1,1], 'last':[1,1,0], 'none':[1]*5,'zero':[0,1], 'pattern':[1]*24+[0]*4+[1]*4+[0]*4+[1]*13+[0], 'broken':[1]*24+[0]*4+[1]*4+[0]*4+[1]*12+[0]+[1], 'mixed':[1]*2+[0]+[1]*13+[0]*17+[1], 'boundary':[1]*2+[0]*32+[1]*2}
 for name,mask in cases.items():
  bodies=[[0]*len(mask),[1-x for x in mask]]+[[2+i]*len(mask) for i in range(7)]
  for i,j in itertools.combinations(range(9),2): assert direct(bodies[i],bodies[j])==changes(bodies[i],bodies[j])
  d,r=direct(*bodies[:2]);tests[name]={'d':d,'runs':r}
 assert tests['pattern']['d']==24 and [r[2]-r[1] for r in tests['pattern']['runs'][:4]]==[4,4,4,13]
 assert [r[2]-r[1] for r in tests['broken']['runs'][:4]]!=[4,4,4,13]
 physical=0; nulls=0; pairs=0
 for t in trials[:4]:
  for a in arms:
   p=rows[t,a];q=rows[t,a+'_NULL']
   for pt,ct in zip(p['pt'],p['S']): assert codec(p['key'],pt,False)==ct and codec(p['key'],ct,True)==pt; physical+=len(ct)
   nullcheck(p,q);nulls+=1
   for row in (p,q):
    b=row['S']; renamed=[[(x*17+3)%83 for x in body] for body in b]
    for i,j in itertools.combinations(range(9),2):
     x=direct(b[i],b[j]);assert x==changes(b[i],b[j])==direct(renamed[i],renamed[j]);pairs+=1
 result={'input':pin(source),'export':pin(G/'ciphertext.jsonl'),'metadata':pin(G/'validator_metadata.jsonl'),'packets':len(rows),'groups':len(trials),'pilot_trials':trials[:4],'pilot_languages':[rows[t,arms[0]]['language'] for t in trials[:4]],'pilot_pairs':pairs,'physical_original_characters':physical,'nulls_validated':nulls,'exhaustive_masks':masks,'fixtures':tests,'elapsed_seconds':time.monotonic()-start,'status':'partial barrier; main forbidden because prior headline exposure and required validator/report/reconstruction barrier is incomplete'}
 (O/'PILOT.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='fixtures'},indent=2))
if __name__=='__main__':main()

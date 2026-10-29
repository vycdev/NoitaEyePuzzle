"""Six-packet construction, complete stream writer and strict finalizer."""
import hashlib,json
from pathlib import Path
from atlas import Atlas,Stream,permute
from metrics import scalar
from structures import passages,summarize,prefix
NS=258000000; LENGTHS=[98,102,117,101,136,123,118,119,113]; ARMS=('TB3','AC3','DC3')
def tb(k,s,decode=False):
 deck=k['deck'][:];out=[]
 if sorted(deck)!=list(range(83)) or len(set(k['read']))!=len(k['read']):raise ValueError('invalid key')
 for symbol in s:
  if decode:
   choices=[a for a,r in enumerate(k['read']) if deck[r]==symbol]
   if len(choices)!=1:raise ValueError('invalid ciphertext')
   a=choices[0]
  else:a=symbol
  u=k['actions'][a]
  if sorted(u)!=list(range(83)) or k['read'][a] in [u[r] for r in k['read']]:raise ValueError('invalid action')
  out.append(a if decode else deck[k['read'][a]]);deck=[deck[x] for x in u]
 return out

def packet(base,arm,control):
 if arm not in ARMS or type(control)!=bool:raise ValueError('wrong arm')
 old=base['key']; A=len(old['read']);pi=permute(A,Stream(NS,'null',base['trial']))
 if arm=='TB3':
  k=dict(old);k['id']='TB3'
  if control:k['read']=[old['read'][i] for i in pi];k['actions']=[old['actions'][i] for i in pi]
  S=[tb(k,s) for s in base['pt']]
  assert all(tb(k,c,True)==s for c,s in zip(S,base['pt']))
 else:
  k={'id':arm,'trial':base['trial'],'deck':old['deck'],'read':old['read']}
  if control:k['pi']=pi
  e=Atlas(k,NS);S=[]
  for s in base['pt']:
   c,_,_=e.gather(s);assert e.scatter(s)==c and e.scatter(c,True)==s;S.append(c)
 if list(map(len,S))!=LENGTHS or any(a==b for row in S for a,b in zip(row,row[1:])):raise ValueError('length/doubles')
 for i in range(9):
  for j in range(i):assert prefix(base['pt'][i],base['pt'][j])==prefix(S[i],S[j])
 return {'model':arm,'control':control,'trial':base['trial'],'language':base['language'],'book':base['book'],'pt':base['pt'],'S':S,'key':k}
def score(q):
 H=passages(q['S']);return {k:q[k] for k in ('model','control','trial','language','book')}|{'scalars':scalar(q['S']),'structure':summarize(q['S'],H),'H':H}
def compare(q,r):
 if any(q[k]!=r[k] for k in ('model','control','trial','language','book')):raise ValueError('packet/score identity')
 d=scalar(q['S'])
 if d!=r['scalars']:raise ValueError('scalar discrepancy')
 H=passages(q['S'])
 if H!=r['H']:raise ValueError('passage discrepancy')
 v=summarize(q['S'],H)
 for k in ('values','hits','closure_status','triangle_failures','triangle_witness'):
  if k=='closure_status' and 'UNKNOWN' in (v[k],r['structure'][k]):continue
  if k in ('values','hits') and (v['closure_status']=='UNKNOWN' or r['structure']['closure_status']=='UNKNOWN'):
   for z in v[k]:
    if z!='closures' and v[k][z]!=r['structure'][k][z]:raise ValueError('structure discrepancy '+z)
  elif v[k]!=r['structure'][k]:raise ValueError('structure discrepancy '+k)
 return True

def finalize(packets,scores,ids,complete=True,verify=True):
 if not complete:raise ValueError('unfinished stream')
 expected={(t,a,c) for t in ids for a in ARMS for c in (False,True)}
 if len(packets)!=len(expected) or len(scores)!=len(expected):raise ValueError('missing rows')
 def index(rows):
  result={}
  for x in rows:
   key=(x['trial'],x['model'],x['control'])
   if key in result:raise ValueError('duplicate rows')
   result[key]=x
  if set(result)!=expected:raise ValueError('wrong arm or trial')
  return result
 p=index(packets);s=index(scores)
 for k in expected:
  if verify:compare(p[k],s[k])
  z=s[k]['scalars'];h=s[k]['H'];v=s[k]['structure']
  if z['den']<=0 or not 0<=z['early']<=z['S2'] or z['E8']!=(z['early']/z['S2'] if z['S2'] else None):raise ValueError('bad scalar')
  if v['values']['passages']!=len(h):raise ValueError('bad structure')
 return {'complete':True,'groups':len(ids),'packets':len(p),'identity_count':len(expected)}

def write_stream(bases,dest):
 dest=Path(dest); ids=[q['trial'] for q in bases];P=[];S=[]
 with (dest/'packets.jsonl').open('x') as pf,(dest/'scores.jsonl').open('x') as sf:
  for base in bases:
   for arm in ARMS:
    for control in (False,True):
     q=packet(base,arm,control);r=score(q);P.append(q);S.append(r)
     pf.write(json.dumps(q,separators=(',',':'))+'\n');sf.write(json.dumps(r,separators=(',',':'))+'\n')
   print('finished group',base['trial'],flush=True)
 result=finalize(P,S,ids)
 result['sha256']={name:hashlib.sha256((dest/name).read_bytes()).hexdigest() for name in ('packets.jsonl','scores.jsonl')}
 (dest/'COMPLETE.json').write_text(json.dumps(result,indent=2)+'\n')
 return result

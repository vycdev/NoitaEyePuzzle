from common import *
import itertools,collections,math,random,functools,statistics
from fractions import Fraction as F
from source_bounds import old,openings
PERMS=list(itertools.permutations(range(3)))
def split(flat,lens):
 out=[];j=0
 for n in lens:out.append(list(flat[j:j+n]));j+=n
 assert j==len(flat);return out
def physical(key,text):
 n=key['n'];a=key['a'];R=key['read'];assert len(set(R))==a and set(R)<=set(key['F']);assert sorted(key['deck'])==list(range(n))
 assert sorted(key['S'])==list(range(n));inverse=[]
 for j,u in enumerate(key['actions']):
  v=key['S'].copy()
  for x,y in key['pairs'][j]:assert x!=y;v[x],v[y]=v[y],v[x]
  assert v==u and R[j] not in [u[r] for r in R]
  inv=[0]*n
  for x,y in enumerate(u):inv[y]=x
  inverse.append(inv)
 initial=[0]*n
 for site,card in enumerate(key['deck']):initial[card]=site
 result=[]
 for body in text:
  pos=initial.copy();out=[]
  for letter in body:out.append(pos.index(R[letter]));pos=[inverse[letter][x] for x in pos]
  result.append(out)
 return result

def align(truth,other,A):
 return min((sum(x!=p[y] for x,y in zip(truth,other)),p) for p in itertools.permutations(range(A)))
def anatomy(truth,other,lens,A,opens):
 d,p=align(truth,other,A);cells=[];j=0
 for b,n in enumerate(lens):
  for t in range(n):
   if truth[j]!=p[other[j]]:cells.append([b,t])
   j+=1
 return dict(differing_characters=d,best_naming=list(p),cells=cells,messages=sorted({b for b,t in cells}),clocks=sorted({t for b,t in cells}),shared=sum(t<min(opens) for b,t in cells),opening=sum(t<=opens[b] for b,t in cells),unshared=sum(t>opens[b] for b,t in cells),beyond_root=any(t!=0 for b,t in cells))
def top_set(rows):
 if not rows:return []
 maximum=max(F(r['A_weight']) for r in rows)
 return [i for i,r in enumerate(rows) if maximum>0 and F(r['A_weight'])==maximum]
def metric(packet,answer,rows,complete=True,packet_id=None):
 p=packet['params'];truth=canon(x for b in answer['plaintext'] for x in b);A=p['a'];L=len(truth)
 if not complete:return dict(id=packet_id,complete=False,gate_safe=False,characters=L,G=None,category='incomplete',truth_top=None,tie_width=None,rivals=[])
 top=top_set(rows);ti=next(i for i,r in enumerate(rows) if r['plaintext']==truth);ds=[align(truth,rows[i]['plaintext'],A)[0] for i in top];worst=max(ds,default=L)
 witnesses=[];rivals=[]
 for i in top:
  ok=physical(rows[i]['key'],split(rows[i]['plaintext'],p['lengths']))==packet['ciphertext'];assert ok
  witnesses.append(ok)
  if rows[i]['plaintext']!=truth:rivals.append(dict(index=i,**anatomy(truth,rows[i]['plaintext'],p['lengths'],A,openings(p))))
 truth_top=ti in top;material=any(50*d>L for d in ds)
 return dict(id=packet_id,complete=True,characters=L,correct_min=L-worst,G=str(F(L-worst,L)),gate_safe=bool(top) and 50*worst<=L and all(witnesses),category='truth_outside_top' if not truth_top else 'material_tie' if material else 'singleton' if len(top)==1 else 'nonmaterial_tie',truth_top=truth_top,tie_width=len(top),top_indices=top,all_top_physical=all(witnesses),catalogue_classes=len(rows),rivals=rivals)
def tail(n,s,p):
 p=F(p);return sum((F(math.comb(n,i))*p**i*(1-p)**(n-i) for i in range(s,n+1)),F(0))
def threshold(n):return next((s for s in range(n+1) if tail(n,s,F(3,4))<F(1,20)),n+1)
def interval(s,n,bits=48):
 if n==0:return [0.,1.]
 def root(fun,target):
  lo=F(0);hi=F(1)
  for _ in range(bits):
   mid=(lo+hi)/2
   if fun(mid)<target:lo=mid
   else:hi=mid
  return [str(lo),str(hi)]
 low=['0','0'] if s==0 else root(lambda p:tail(n,s,p),F(1,40))
 high=['1','1'] if s==n else root(lambda p:tail(n,s+1,p),F(39,40))
 return dict(lower=float(F(low[0])),upper=float(F(high[1])),lower_bracket=low,upper_bracket=high,method='Clopper-Pearson two-sided 95%, exact rational binomial inversion, outward 2^-48 brackets')
def forecast(s,n):
 ci=interval(s,n);p=F(s,n);fun=lambda q:4*q**3-3*q**4
 return dict(success=s,attempted=n,rate=float(p),exact_rate=str(p),interval95=ci,three_of_four=float(fun(p)),three_of_four_exact=str(fun(p)),three_of_four_interval95=[float(fun(F(ci['lower_bracket'][0]))),float(fun(F(ci['upper_bracket'][1])))],qualification='IID plug-in character-clause forecast only, no null/readability/solver gate forecast; collection stopped on tie count, so fixed-n CP is descriptive, not optional-stopping coverage')
def saved_refs():
 for root,n in [(OLD,9),(FAST,9),(N7,7)]:
  fn='POWER_POS_SELECTION.json' if n==7 else 'STAGE2_SELECTION.json'
  for r in json.loads((root/fn).read_text())['candidates']:yield root,n,r

def authenticate():
 clock('stage1_authentication_before');pins={};man={};records=[]
 for root in (OLD,FAST,N7):
  m=root/'GENERATED_MANIFEST.json';pins[str(m.relative_to(REPO))]=digest(m);man[root]={r['path']:r for r in json.loads(m.read_text())['files']}
 for root,n,r in saved_refs():
  stem=r['stem'];complete=r.get('complete',True)
  subs=[f'generated/solver/{stem}.input.json',f'generated/evaluator/{stem}.answer.json']
  if complete:subs +=[f'generated/solver/{stem}.{s}' for s in ['catalogue.json','output.json','native']]
  for sub in subs:
   f=root/sub;m=man[root][sub];assert f.stat().st_size==m['bytes'] and digest(f)==m['sha256'],str(f);records.append(dict(path=str(f.relative_to(REPO)),sha256=m['sha256'],bytes=m['bytes']))
 for fn in ['RIVAL_ROWS.json','DERIVATION.json','PROJECTION_FREEZE.json','AUTHENTICATION.json']:
  f=S716/fn;pins[str(f.relative_to(REPO))]=digest(f)
 save('AUTHENTICATION.json',dict(status='PASS',files=records,pins=pins,checkpoint=clock('authentication_complete')))
 return records

def saved_census():
 rows=[];lemma=[]
 for root,n,r in saved_refs():
  stem=r['stem'];packet=json.loads((root/f'generated/solver/{stem}.input.json').read_text());answer=json.loads((root/f'generated/evaluator/{stem}.answer.json').read_text());complete=r.get('complete',True)
  data=json.loads((root/f'generated/solver/{stem}.output.json').read_text())['rows'] if complete else []
  row=metric(packet,answer,data,complete,stem);row.update(N=n,source_root=str(root.relative_to(REPO)));rows.append(row)
  if row['category']=='material_tie':assert row['G']=='116/125',(stem,row)
  for rival in row['rivals']:
   key=answer['key'];truth=[x for b in answer['plaintext'] for x in b];ot=data[rival['index']]['plaintext'];_,pm=align(truth,ot,3);b=pm[ot[0]];a=truth[0]
   va=key['actions'][a].index(key['read'][a]);vb=key['actions'][b].index(key['read'][b]);ok=va==vb
   changed=[bdy.copy() for bdy in answer['plaintext']]
   for bdy in changed:bdy[0]=b
   deck=[key['deck'][key['actions'][a][key['actions'][b].index(site)]] for site in range(key['n'])]
   witness={**key,'deck':deck};replay=physical(witness,changed)==packet['ciphertext']
   assert ok==replay
   lemma.append(dict(id=stem,rival_index=rival['index'],a=a,b=b,predecessor_a=va,predecessor_b=vb,condition=ok,replay=replay,root_only=not rival['beyond_root']))
 save('SAVED_ROWS.json',dict(rows=rows));summaries={}
 for n in (9,7):
  rs=[r for r in rows if r['N']==n];summaries[str(n)]=dict(categories=dict(collections.Counter(r['category'] for r in rs)),truth_top=sum(r['truth_top'] is True for r in rs),forecast=forecast(sum(r['gate_safe'] for r in rs),len(rs)),widths=dict(collections.Counter(str(r['tie_width']) for r in rs)))
 save('STAGE1.json',dict(status='PASS',summary=summaries,material_tie_G='116/125',lemma_comparison=lemma,checkpoint=clock('stage1_census_checkpoint')))
 print(summaries,flush=True)

if __name__=='__main__':authenticate();saved_census()

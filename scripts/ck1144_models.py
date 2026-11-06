"""Explicit placement-order chained-key puzzle machines.

Primer reductions are modular sums used as output-key cuts, not replay of the
host action stream. PT_REPLAY and CT_REPLAY_ONE explicitly replay host actions.
Every body emits then updates; charts and local phase clocks are those of the
pinned hosts. No additional hidden per-body keys are introduced.
"""
from ck1144_common import *
M96=load_pure(ROOT/'scripts/m96_1141_models.py')
M93=load_pure(ROOT/'scripts/m93_1126_models.py')
HOSTS=['DENSITY_QUAD','READER_EXCHANGE_K0']
VARIANTS=[
 dict(id='RESET',source='control',rule='Independent host reset.'),
 dict(id='FINAL_STATE',source='final state',rule='Previous final full dial vector/deck becomes next initial vector/deck; local clock resets.'),
 dict(id='CT_LAST',source='ciphertext primer',rule='Previous last framed ciphertext glyph is an additive output-key primer/cut, modulo n.'),
 dict(id='CT_TAIL4',source='ciphertext primer',rule='Sum of previous last four framed ciphertext glyphs is an additive output-key primer, modulo n.'),
 dict(id='CT_SUM',source='ciphertext primer',rule='Sum of the whole previous framed ciphertext body is an additive output-key primer, modulo n.'),
 dict(id='CT_FIRST',source='ciphertext primer',rule='Previous first framed ciphertext glyph is an additive output-key primer, modulo n; this is original c1, not dropped original c0.'),
 dict(id='PT_LAST',source='plaintext primer',rule='Previous last A27 source rank is an additive output-key primer, modulo n.'),
 dict(id='PT_TAIL4',source='plaintext primer',rule='Sum of previous last four A27 source ranks is an additive output-key primer, modulo n.'),
 dict(id='PT_SUM',source='plaintext primer',rule='Sum of the whole previous A27 source body is an additive output-key primer, modulo n.'),
 dict(id='LENGTH_CUT',source='length cut',rule='Previous full framed body length modulo n is an additive output-key cut.'),
 dict(id='ROTATE_LENGTH',source='length cut',rule='Rotate previous starting dial vector/deck by previous full body length; accumulate rotations. Discard final deck updates for this rule.'),
 dict(id='TRIPLE_FINAL',source='triple carry',rule='Each consecutive triple uses one common start, reset for each body inside it; next triple starts at the final state of the preceding triple last body.'),
 dict(id='DELAY49_FINAL',source='delayed carry',rule='Reset through local cells0..48. At49 overwrite the host state with previous body final state. Local chart/phase clock is unchanged.'),
 dict(id='DELAY49_CT_LAST',source='delayed carry',rule='Previous last ciphertext glyph cuts the output key only at local t>=49.'),
 dict(id='PT_REPLAY',source='plaintext primer',rule='Reset host then replay all previous body source actions, discarding emissions; continue from that state. In dial host advance initial phase by previous length.'),
 dict(id='CT_REPLAY_ONE',source='ciphertext primer',rule='Reset host then replay one source action of rank previous last ciphertext modulo A, discarding emission. Dial host advances initial phase by one.')]

def descriptor(host,n=83,A=27,P=49):
 return dict(host=host,n=n,A=A,P=P,switch=49 if n==83 else 2,period=P,bank_recipe=0,mode=0)
def cut(v,pt,ct,n):
 if not ct:return 0
 if v in ['CT_LAST','DELAY49_CT_LAST']:return ct[-1][-1]%n
 if v=='CT_TAIL4':return sum(ct[-1][-4:])%n
 if v=='CT_SUM':return sum(ct[-1])%n
 if v=='CT_FIRST':return ct[-1][0]%n
 if v=='PT_LAST':return pt[-1][-1]%n
 if v=='PT_TAIL4':return sum(pt[-1][-4:])%n
 if v=='PT_SUM':return sum(pt[-1])%n
 if v=='LENGTH_CUT':return len(ct[-1])%n
 return 0

def key_draw(host,seed,n=83,P=49):
 r=random.Random(seed)
 return [r.randrange(n) for _ in range(P)] if host==HOSTS[0] else [r.randrange(1,n),r.randrange(n)]
def keyspace(d):
 n=d['n']
 return itertools.product(range(n),repeat=d['P']) if d['host']==HOSTS[0] else itertools.product(range(1,n),range(n))
def initial_state(d,key):return tuple(key) if d['host']==HOSTS[0] else tuple(range(d['n']))
def phase(d,b,t):
 if t<d['switch']:return t%d['P']
 return (t-[54,57,60,50,52,54,56,58,60][b])%d['P']
def starts(d,v,key,pt,ct,finals,b):
 n=d['n'];base=initial_state(d,key);shift=0
 if v=='FINAL_STATE' and b:return finals[-1],0
 if v=='TRIPLE_FINAL' and b>=3:return finals[3*(b//3)-1],0
 if v=='ROTATE_LENGTH':
  m=sum(map(len,pt))%len(base);return base[m:]+base[:m],0
 if v in ['PT_REPLAY','CT_REPLAY_ONE'] and b:
  word=pt[-1] if v=='PT_REPLAY' else [ct[-1][-1]%d['A']]
  if d['host']==HOSTS[0]:return base,len(word)%d['P']
  U=M93['actions']('READER_EXCHANGE',0,n,d['A']);s=base
  for a in word:s=tuple(s[x] for x in U[a])
  return s,0
 return base,shift

def encode(d,v,key,pt,trace=False):
 n,A=d['n'],d['A'];B=M96['bank'](0,n,A) if d['host']==HOSTS[0] else tuple(range(A));U=None if d['host']==HOSTS[0] else M93['actions']('READER_EXCHANGE',0,n,A)
 ct=[];finals=[];tr=[]
 for b,row in enumerate(pt):
  s,shift=starts(d,v,key,pt[:b],ct,finals,b);off=cut(v,pt[:b],ct,n);out=[];enter=s
  for t,a in enumerate(row):
   if v=='DELAY49_FINAL' and b and t==d['switch']:s=finals[-1]
   if d['host']==HOSTS[0]:
    z=(B[a]+s[(phase(d,b,t)+shift)%d['P']])%n
    if t>=d['switch']:z=M96['chart'](b,n)[z]
   else:
    z=(key[0]*s[a]+key[1])%n;s=tuple(s[x] for x in U[a])
   out.append((z+(off if v!='DELAY49_CT_LAST' or t>=d['switch'] else 0))%n)
  ct.append(out);finals.append(s);tr.append(dict(body=b,start=list(enter),final=list(s),phase_shift=shift,cut=off))
 return (ct,tr) if trace else ct

def literal(d,v,key,pt):
 """Separate card-push/deck rotation implementation; no encode/starts/cut."""
 n,A=d['n'],d['A'];paid=d['host']==HOSTS[0];out=[];ends=[]
 if not paid:
  U=M93['actions']('READER_EXCHANGE',0,n,A);invs=[]
  for u in U:
   iv=[0]*n
   for x,y in enumerate(u):iv[y]=x
   invs.append(iv)
 for b,row in enumerate(pt):
  if paid:
   wheel=list(key)
   if v=='ROTATE_LENGTH':
    k=sum(len(r) for r in pt[:b])%d['P'];wheel=wheel[k:]+wheel[:k]
   if v=='FINAL_STATE' and b:wheel=ends[-1][:]
   if v=='TRIPLE_FINAL' and b>=3:wheel=ends[3*(b//3)-1][:]
   shift=(len(pt[b-1]) if v=='PT_REPLAY' else 1 if v=='CT_REPLAY_ONE' else 0)%d['P'] if b else 0
  else:
   pos=list(range(n))
   if v=='ROTATE_LENGTH':pos=[(x-sum(map(len,pt[:b])))%n for x in pos]
   if v=='FINAL_STATE' and b:pos=ends[-1][:]
   if v=='TRIPLE_FINAL' and b>=3:pos=ends[3*(b//3)-1][:]
   word=pt[b-1] if v=='PT_REPLAY' and b else [out[-1][-1]%A] if v=='CT_REPLAY_ONE' and b else []
   for a in word:pos=[invs[a][x] for x in pos]
  q=0
  if b:
   if v in ['CT_LAST','DELAY49_CT_LAST']:q=out[-1][-1]
   elif v=='CT_TAIL4':q=sum(out[-1][-4:])
   elif v=='CT_SUM':q=sum(out[-1])
   elif v=='CT_FIRST':q=out[-1][0]
   elif v=='PT_LAST':q=pt[b-1][-1]
   elif v=='PT_TAIL4':q=sum(pt[b-1][-4:])
   elif v=='PT_SUM':q=sum(pt[b-1])
   elif v=='LENGTH_CUT':q=len(pt[b-1])
  cy=[]
  for t,a in enumerate(row):
   if v=='DELAY49_FINAL' and b and t==d['switch']:
    if paid:wheel=ends[-1][:]
    else:pos=ends[-1][:]
   if paid:
    sites=list(range(n));p=(t%d['P'] if t<d['switch'] else (t-[54,57,60,50,52,54,56,58,60][b])%d['P']);k=wheel[(p+shift)%d['P']];sites=sites[k:]+sites[:k];z=sites[M96['bank'](0,n,A)[a]]
    if t>=d['switch']:z=M96['chart'](b,n)[z]
   else:z=(key[0]*pos.index(a)+key[1])%n;pos=[invs[a][x] for x in pos]
   cy.append((z+(q if v!='DELAY49_CT_LAST' or t>=d['switch'] else 0))%n)
  out.append(cy);ends.append(wheel if paid else pos)
 return out

def tree_ok(ct,tree=TREE,mask=True):
 return all(lcp(ct[i],ct[j])==f for i,j,f in tree) and (not mask or [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK)

def skeleton(lengths=L):
 """A small-letters witness of all36forks and the exact49mask."""
 pt=[[2]*l for l in lengths]
 for b in range(3,9):pt[b][2:5]=[3]*3
 pt[3][5]=2;pt[5][5]=3
 for b in [4,6,7,8]:pt[b][5:9]=[4]*4
 pt[4][9]=2
 for b in [6,7,8]:pt[b][9:20]=[3]*11
 for b,a in [(6,2),(7,3),(8,4)]:pt[b][20]=a
 pt[1][24:28]=[3]*4;pt[1][32:36]=[3]*4;pt[2][24]=4
 return pt

def close_identity(row,length):
 """Explicit positive identity words of lengths4,30,57 for RX K0."""
 U=M93['actions']('READER_EXCHANGE',0,83,27);runs=[]
 for a,group in itertools.groupby(row):runs.append((a,len(list(group))))
 tail=[]
 for a,count in reversed(runs):
  assert a in [2,3,4,5,6,7];tail.extend([a]*((-count)%4))
 base=row+tail;remaining=length-len(base)
 for z in range(remaining//57+1):
  for y in range(remaining//30+1):
   q=remaining-57*z-30*y
   if q>=0 and q%4==0:
    result=base+[23]*57*z+[1,14]*15*y+[2]*(q//4*4)
    s=tuple(range(83))
    for a in result:s=tuple(s[x] for x in U[a])
    assert s==tuple(range(83)) and len(result)==length
    return result
 raise AssertionError(('IDENTITY_COMPLETION',length,len(base)))

def witness(d,v):
 paid=d['host']==HOSTS[0];key=[0]*49 if paid else [1,0];pt=skeleton();rng=random.Random(1144000000+HOSTS.index(d['host'])*100+next(i for i,x in enumerate(VARIANTS) if x['id']==v));prov=[]
 if v=='CT_FIRST':
  if paid:
   for row in pt:row[0]=0
  else:key=[1,81]
 if paid and v=='CT_LAST':
  dom=[set(range(83)) for _ in range(49)];B=M96['bank'](0)
  for b,l in enumerate(L):
   z=M96['chart'](b).index(0);dom[phase(d,b,l-1)].intersection_update((z-a)%83 for a in B)
  assert all(dom),'CLOSING_DIAL_DOMAIN_EMPTY'
  key=[min(x) for x in dom]
 if not paid and v in ['FINAL_STATE','TRIPLE_FINAL','PT_REPLAY']:
  hs=[49,49,25,6,10,6,21,21,21];pt=[close_identity(row[:h],l) for row,h,l in zip(pt,hs,L)]
 elif v in ['CT_LAST','CT_TAIL4','CT_SUM','PT_LAST','PT_TAIL4','PT_SUM']:
  U=None if paid else M93['actions']('READER_EXCHANGE',0);B=M96['bank'](0)
  for b,length in enumerate(L):
   h=[49,49,25,6,10,6,21,21,21][b];prefix=pt[b][:h]
   for trial in range(1000):
    row=prefix+[rng.randrange(27) for _ in range(length-h)]
    if v=='PT_LAST':row[-1]=0;good=True
    elif v=='PT_TAIL4':row[-4:]=[0]*4;good=True
    elif v=='PT_SUM':
     a=(-sum(row[:-1]))%83;good=a<27
     if good:row[-1]=a
    else:
     s=tuple(range(83));cy=[]
     for t,a in enumerate(row[:-2]):
      if paid:z=(B[a]+key[phase(d,b,t)])%83;z=z if t<49 else M96['chart'](b)[z]
      else:z=(key[0]*s[a]+key[1])%83;s=tuple(s[x] for x in U[a])
      cy.append(z)
     good=False
     for a in range(27):
      if paid:z=M96['chart'](b)[(B[a]+key[phase(d,b,length-2)])%83];ss=s
      else:z=(key[0]*s[a]+key[1])%83;ss=tuple(s[x] for x in U[a])
      for aa in range(27):
       zz=M96['chart'](b)[(B[aa]+key[phase(d,b,length-1)])%83] if paid else (key[0]*ss[aa]+key[1])%83
       target=zz if v=='CT_LAST' else sum(cy[-2:])+z+zz if v=='CT_TAIL4' else sum(cy)+z+zz
       if target%83==0:row[-2:]=[a,aa];good=True;break
      if good:break
    if good:pt[b]=row;prov.append(dict(body=b,closing_trials=trial+1));break
   else:raise AssertionError(('NO_CLOSURE',d['host'],v,b))
 ct,tr=encode(d,v,key,pt,True)
 assert literal(d,v,key,pt)==ct,'INDEPENDENT_LITERAL'
 assert tree_ok(ct),(d['host'],v,[(i,j,f,lcp(ct[i],ct[j])) for i,j,f in TREE if lcp(ct[i],ct[j])!=f])
 return dict(descriptor=d,variant=v,key=key,plaintext=pt,ciphertext=ct,trace=tr,closure=prov,scope='Existence certificate for exact opening tree/mask only; arbitrary A27 source, no language/power credit.')

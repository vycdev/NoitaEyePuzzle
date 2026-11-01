print('785_INSTRUMENT_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sampler785 import *
def reference(k,ct,cap=20000,all_bindings=False):
 n=k['n'];flat=flatten(ct);L=len(flat);starts=set();z=0
 for row in ct:starts.add(z);z+=len(row)
 bind=[-1]*n;used=set();text=[-1]*L;out=dict(DL=0,nodes=0,capped=False,bindings=0,completions=[]);stop=False
 def dfs(t,deck,hist):
  nonlocal stop
  if stop or out['capped']:return
  if out['nodes']>=cap:out['capped']=True;return
  out['nodes']+=1;out['DL']=max(out['DL'],t)
  if t==L:
   out['bindings']+=1;out['completions'].append(dict(text=text.copy(),binding=bind.copy()));stop=not all_bindings;return
  if t in starts:deck=list(range(n));hist=[]
  q=hist[-k['d']:] if k['d'] else [];sh=sum(x+1 for x in q);B=k['B'] if k['law']=='R' else k['read'];lab=flat[t]
  for j in range(k['a']):
   card=deck[B[(j+sh)%len(B)]];fresh=bind[lab]<0
   if (card in used) if fresh else bind[lab]!=card:continue
   if fresh:bind[lab]=card;used.add(card)
   text[t]=j;old=hist[-k['d']] if k['d'] and len(hist)>=k['d'] else -1
   if not k['d']:old=j
   U=k['S'] if old<0 else k['actions'][old];dfs(t+1,[deck[x] for x in U],hist+[j])
   if fresh:bind[lab]=-1;used.remove(card)
   if stop or out['capped']:return
 dfs(0,list(range(n)),[]);return out
def brute(k,ct):
 global _lib
 import sampler785 as s
 if s._lib is None:dl(k,ct)
 B=k['B'] if k['law']=='R' else k['read'];arr=lambda xs:(ctypes.c_int*len(xs))(*xs);flat=flatten(ct);starts=flatten([[1]+[0]*(len(row)-1) for row in ct]);return s._lib.brute785(k['n'],k['a'],len(flat),k['d'],len(B),arr(flat),arr(starts),arr(B),arr(flatten(k['actions'])))
def decoder_checks():
 rows=[]
 for law,n,a,d in itertools.product(['R','I'],[6,7],[2,3],[0,3]):
  p=dict(n=n,a=a,d=d,k=2,law=law)
  for z in range(8):
   r=random.Random(785050000+n*10000+a*1000+d*100+z);true=draw(p,r,True);ct=encode(true,[[r.randrange(a) for _ in range(6)] for b in range(2)]);key=draw(p,r) if z%2 else true
   for allb,cap in [(False,20000),(True,20000),(True,25)]:
    x=dl(key,ct,cap,allb);y=reference(key,ct,cap,allb);assert x==y,(p,z,x,y)
   x=dl(key,ct);bm=brute(key,ct);assert x['DL']==bm
   rows.append(dict(**p,z=z,exhaustive_decks=math.factorial(n),DL=x['DL'],nodes=x['nodes'],brute_DL=bm,all_fields_equal=True))
 save('DECODER_CONTROLS.json',dict(rows=rows,comparisons=len(rows)*3,brute_decks=sum(r['exhaustive_decks'] for r in rows),pass_=True))
def catalogue_checks():
 from cnf_model785 import Encoding,compiler
 rows=[]
 for law in ['R','I']:
  for z in range(12):
   n=5 if law=='R' else 4;a=2;d=0 if z%2==0 else 3;p=dict(n=n,a=a,d=d,k=2,law=law,lengths=[3,3]);r=random.Random(785060000+z);true=draw(p,r,True);ct=encode(true,[[r.randrange(a) for _ in range(3)] for b in range(2)]);pk=dict(params=p,ciphertext=ct)
   # Literally enumerate every legal action tuple, bank and labelled reset deck.
   Bs=[list(range(0,n-1,2))] if law=='R' else [list(b) for b in banks(n,a)];texts=set();keys=0
   for B in Bs:
    Y=[x for x in range(n) if x not in B];opts=list(itertools.product(itertools.combinations(B,2),itertools.combinations(Y,2)))
    for actions in itertools.product(opts,repeat=a):
     K={**true,'B':B,'read':[2*j for j in range(a)] if law=='R' else B,'pairs':[[list(x),list(y)] for x,y in actions]};K['actions']=[]
     for ps in K['pairs']:
      T=list(range(n))
      for x,y in ps:T[x],T[y]=T[y],T[x]
      K['actions'].append([(x+1)%n for x in T])
     for deck in itertools.permutations(range(n)):
      K['deck']=list(deck);pt=positions(K,ct,True);keys+=1
      if pt is not None:texts.add(tuple(flatten(pt)))
   E=Encoding(pk,source=False);C=compiler('g4')(E.model);C.sync();found=set()
   while C.solver.solve():
    model=set(x for x in C.solver.get_model() if x>0);v=lambda x:C.value(model,x);seq=tuple(v(x) for x in E.flat);key=E.witness(v);assert legal(key,p) and encode(key,split(seq,p['lengths']))==ct;found.add(seq);C.add([-C.lit(x.index,y) for x,y in zip(E.flat,seq)])
   C.solver.delete();assert found==texts,(law,z,found,texts);rows.append(dict(law=law,z=z,n=n,a=a,d=d,brute_keys=keys,classes=len({tuple(canon(x)) for x in texts}),numeric_texts=len(texts),exact_identity=True))
 save('CATALOGUE_IDENTITY.json',rows)
if __name__=='__main__':
 clock('stage3_before');decoder_checks();clock('stage3_decoder_checkpoint');catalogue_checks();clock('stage3_catalogue_checkpoint')

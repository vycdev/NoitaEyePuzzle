from pc1118_model import *
import numpy as np
# Independent literal physical replay only, no production inverse dependency.
def literal(m,pt,naming):
 out=[]
 for b,row in enumerate(pt):
  n=m['n'];p=list(range(n));fixed={(x+m['switch'])%n for x in m['bank']};route=sorted(set(range(n))-fixed,key=lambda x:((x*x+(b+1)*x)%n,x))
  if b:
   for j,x in enumerate(route):p[x]=route[(j+7*b+1)%len(route)]
  q=0;body=[]
  for t,a in enumerate(row):
   x=(m['bank'][a]+q)%n;body.append(naming[p[x]if t>=m['switch']else x]);q+=1+int(a in m['R'])
  out.append(body)
 return out

def literal_inverse(m,ct,naming):
 out=[];ip={y:x for x,y in enumerate(naming)}
 for b,row in enumerate(ct):
  n=m['n'];p=list(range(n));fixed={(x+m['switch'])%n for x in m['bank']};route=sorted(set(range(n))-fixed,key=lambda x:((x*x+(b+1)*x)%n,x))
  if b:
   for j,x in enumerate(route):p[x]=route[(j+7*b+1)%len(route)]
  q=0;pt=[]
  for t,y in enumerate(row):
   raw=ip[y]if t<m['switch']else p.index(ip[y]);value=(raw-q)%n
   if value not in m['bank']:return None
   a=m['bank'].index(value);pt.append(a);q+=1+int(a in m['R'])
  out.append(pt)
 return out

def exhaustive(m,ct,hits,rule):
 ys=sorted(set(sum(ct,[])));keys=set();texts=set();legal=0
 for sig in itertools.permutations(range(m['n'])):
  pt=literal_inverse(m,ct,sig)
  if pt is None or not rule_holds(pt,hits,rule):continue
  keys.add(tuple(sig.index(y)for y in ys));texts.add(tuple(map(tuple,pt)));legal+=1
 # Independent enumeration of source words and injective ciphertext naming.
 source_texts=set();cells=sum(map(len,ct))
 for flat in itertools.product(range(m['A']),repeat=cells):
  pt=[];offset=0
  for row in ct:pt.append(list(flat[offset:offset+len(row)]));offset+=len(row)
  def independent_core(h):
   size=max(rule['min_length'],h['n']-2*rule['max_trim'])
   for trim in range(rule['max_trim']+1):
    if size>h['n']or not 0<=h['n']-size-trim<=rule['max_trim']:continue
    mismatches=sum(pt[h['i']][h['s']+trim+k]!=pt[h['j']][h['u']+trim+k]for k in range(size))
    if mismatches<=rule['breaks']:return True
   return False
  if sum(independent_core(h)for h in hits)<max(rule['floor_absolute'],math.ceil(rule['floor_fraction']*len(hits))):continue
  physical=literal(m,pt,list(range(m['n'])));f={};g={};okay=True
  for x,y in zip(sum(physical,[]),sum(ct,[])):
   if(x in f and f[x]!=y)or(y in g and g[y]!=x):okay=False;break
   f[x]=y;g[y]=x
  if okay:source_texts.add(tuple(map(tuple,pt)))
 assert source_texts==texts
 return keys,texts,dict(namings=math.factorial(m['n']),legal_full_namings=legal,source_words=m['A']**cells)

def small_and_full():
 clock('stage2_controls_before');assert (R/'SOUNDNESS1118.md').exists();rng=random.Random(1118010000);reduced=[];full=[];faults=[]
 for i in range(12):
  m=member((0,1),(i%2,),7,2);m['switch']=2+i%2;pt=[[rng.randrange(2)for _ in range(4)]for _ in range(2)];hits=[dict(i=0,j=1,s=0,u=1,n=3),dict(i=0,j=1,s=1,u=0,n=2)];sig=list(range(7));rng.shuffle(sig);ct=literal(m,pt,sig)
  if i%4==3:ct[1][2]=ct[1][1]
  rule=dict(min_length=2,max_trim=i%2,breaks=i%2,floor_fraction=[.5,1][i%2],floor_absolute=1)
  ek,et,oracle=exhaustive(m,ct,hits,rule);o=solve(m,ct,hits,rule,cap=60,limit=20000);ys=sorted(set(sum(ct,[])));ak={tuple(w['naming'].index(y)for y in ys)for w in o['witnesses']};at={tuple(map(tuple,w['text']))for w in o['witnesses']}
  assert o['count_exact']and ak==ek and at==et,('REDUCED_DISAGREEMENT',i,o['status'],len(ak),len(ek))
  reduced.append(dict(case=i,exact_key_count=len(ak),exact_plaintext_classes=len(at),empty=not ak,oracle=oracle,rule=rule))
 rule=dict(min_length=30,max_trim=0,breaks=1,floor_fraction=1,floor_absolute=1)
 for i,m in enumerate(read(R/'MEMBERS1118.json')[::100][:4]):
  pt=[[rng.randrange(27)for _ in range(length)]for length in L];hits=[dict(i=0,j=1,s=40,u=55,n=30),dict(i=2,j=3,s=65,u=60,n=30)];pt[1][55:85]=pt[0][40:70];pt[3][60:90]=pt[2][65:95]
  if i%2:pt[1][65]=(pt[1][65]+1)%27
  sig=list(range(83));rng.shuffle(sig);ct=literal(m,pt,sig);assert ct==encode(m,pt,sig)and literal_inverse(m,ct,sig)==pt
  o=solve(m,ct,hits,rule,30,256,supplied=sig);assert o['count_exact']and o['key_count']==1 and o['witnesses'][0]['text']==pt
  p=G/f'controls/full{i}.json';write(p,dict(member=m,plaintext=pt,naming=sig,ciphertext=ct,passages=hits));full.append(dict(case=i,exact_characters=sum(L),key_count=1,artifact=pin(p),seconds=o['seconds']))
 base=read(ROOT/full[0]['artifact']['path']);m=base['member'];sig=base['naming'];pt=base['plaintext'];ct=base['ciphertext'];hits=[base['passages'][0]]
 for kind in ['two_altered_letters_inside_core','wrong_alignment','contradictory_crib','wrong_emission']:
  bad=copy.deepcopy(ct);hh=copy.deepcopy(hits);crib=None
  if kind=='two_altered_letters_inside_core':
   mutated=copy.deepcopy(pt)
   for t in [60,65]:mutated[1][t]=(mutated[1][t]+1)%27
   bad=literal(m,mutated,sig);assert literal_inverse(m,bad,sig)==mutated and not rule_holds(mutated,hh,rule);proof='Unique supplied-key inverse has exactly two differing ranks at core offsets5and10. One-break rule with zero trim and required sole core cannot hold.'
  elif kind=='wrong_alignment':
   hh[0]['u']+=1;assert not rule_holds(pt,hh,rule);proof='Unique supplied-key inverse violates shifted required one-break core.'
  elif kind=='contradictory_crib':
   crib=[[-1]*len(row)for row in pt];crib[0][5]=(pt[0][5]+1)%27;assert crib[0][5]!=literal_inverse(m,ct,sig)[0][5];proof='Supplied naming fixes rank at0,5; contradictory rank crib has no legal witness.'
  else:
   bad[0][0]=next(y for y in range(83)if literal_inverse(m,[[y]],sig)is None);assert literal_inverse(m,bad,sig)is None;proof='Supplied naming maps reset emission outside frozen read bank.'
  fp=R/f'FAULT_PREMISE_{kind}_1118.json';write(fp,dict(kind=kind,proof=proof,supplied_key=True,premise_proved_before_call=True,rule=rule))
  o=solve(m,bad,hh,rule,30,256,supplied=sig,crib=crib);assert o['count_exact']and o['key_count']==0,(kind,o['status']);faults.append(dict(kind=kind,EMPTY=True,premise=pin(fp),seconds=o['seconds']))
 return dict(status='PASS',soundness=pin(R/'SOUNDNESS1118.md'),reduced=reduced,full=full,faults=faults,disagreements=0,exact_full_characters=4*sum(L),exhaustive_namings=sum(x['oracle']['namings']for x in reduced),source_words=sum(x['oracle']['source_words']for x in reduced))

def mutant_call(row):
 fr=read(ROOT/'results/passeq_1115_20261106/PILOT_FREEZE1115.json');c=fr['cases'][row['case']];ct=read(ROOT/c['input'if row['kind']=='plant'else'null']['path'])['ciphertext'];defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals());hits=independent_detect(ct);m=next(m for m in read(R/'MEMBERS1118.json')if m['name']==row['member']);o=solve_all(m,ct,hits,cap=60,limit=256)
 assert o['count_exact']and o['key_count']==row['key_count'],('ALL_CORE_MUTANT_MISMATCH',row['case'],row['kind'],row['member'],o['status'])
 return dict(case=row['case'],kind=row['kind'],member=row['member'],key_count=o['key_count'],count_exact=True,seconds=o['seconds'],historical_key_count=row['key_count'])

def main():
 from concurrent.futures import ProcessPoolExecutor
 try:
  result=small_and_full();write(G/'controls/small_and_full.json',result)
  rows=read(ROOT/'results/passeq_1115_20261106/PILOT_OUTPUT_SEAL1115.json')['rows'];assert len(rows)==168
  clock('stage2_all_core_mutant_before')
  with ProcessPoolExecutor(max_workers=2)as pool:mutants=list(pool.map(mutant_call,rows))
  result['all_cores_imposed_mutant']=dict(calls=len(mutants),rows=mutants,historical_count_reproduced=all(x['key_count']==x['historical_key_count']for x in mutants),key_count=sum(x['key_count']for x in mutants));write(R/'CONTROLS1118.json',result)
 except Exception as e:
  write(R/'CONTROLS1118.json',dict(status='CONTROL_FAIL',error=repr(e)));raise
 clock('stage2_controls_complete',reduced=12,full=4,faults=4,mutant_calls=168)
if __name__=='__main__':main()

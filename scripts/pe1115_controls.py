from pe1115_model import *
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

def exhaustive(m,ct,hits):
 ys=sorted(set(sum(ct,[])));keys=set();texts=set();rawtexts=set();legal=0
 for sig in itertools.permutations(range(m['n'])):
  pt=literal_inverse(m,ct,sig)
  if pt is None:continue
  rawtexts.add(tuple(map(tuple,pt)))
  if not copies_hold(pt,hits):continue
  keys.add(tuple(sig.index(y)for y in ys));texts.add(tuple(map(tuple,pt)));legal+=1
 # Independently enumerate source words, hence every possible tick word too.
 source_texts=set();tickwords=set();cells=sum(map(len,ct));lengths=list(map(len,ct))
 for flat in itertools.product(range(m['A']),repeat=cells):
  off=0;pt=[]
  for length in lengths:pt.append(list(flat[off:off+length]));off+=length
  tickwords.add(tuple(int(a in m['R'])for a in flat))
  if not copies_hold(pt,hits):continue
  physical=literal(m,pt,list(range(m['n'])));pairs=list(zip(sum(physical,[]),sum(ct,[])));f={};g={};okay=True
  for x,y in pairs:
   if(x in f and f[x]!=y)or(y in g and g[y]!=x):okay=False;break
   f[x]=y;g[y]=x
  if okay:source_texts.add(tuple(map(tuple,pt)))
 assert source_texts==texts
 return keys,texts,dict(namings=math.factorial(m['n']),legal_full_namings=legal,source_words=m['A']**cells,tick_words=len(tickwords),passage_off_classes=len(rawtexts))

def main():
 clock('stage1_controls_before');assert (R/'SOUNDNESS1115.md').exists();rng=random.Random(1115010000);reduced=[];full=[];faults=[];mutants=[]
 for i in range(12):
  m=member((0,1),(i%2,),7,2);m['switch']=2+i%2;pt=[[rng.randrange(2)for _ in range(4)]for _ in range(2)];h=[dict(i=0,j=1,s=0,u=1,n=2)];pt[1][1:3]=pt[0][:2];sig=list(range(7));rng.shuffle(sig);ct=literal(m,pt,sig)
  if i%4==3:ct[1][2]=ct[1][1]
  ek,et,c=exhaustive(m,ct,h);o=solve(m,ct,h,cap=60,limit=20000);ys=sorted(set(sum(ct,[])));ak={tuple(w['naming'].index(y)for y in ys)for w in o['witnesses']};at={tuple(map(tuple,w['text']))for w in o['witnesses']}
  assert o['count_exact']and ak==ek and at==et,('REDUCED_DISAGREEMENT',i,o['status'],len(ak),len(ek))
  off=solve(m,ct,[],cap=60,limit=20000,passage_off=True);assert off['count_exact']and off['plaintext_classes']==c['passage_off_classes']
  reduced.append(dict(case=i,exact_key_count=len(ak),exact_plaintext_classes=len(at),empty=not ak,oracle=c,branches=o['branches']))
  mutants.append(dict(case=i,off_classes=off['plaintext_classes'],original1105_classes=c['passage_off_classes'],exact_equal=True))
 for i,m in enumerate(read(R/'MEMBERS1115.json')[::100][:4]):
  pt=[[rng.randrange(27)for _ in range(length)]for length in L];h=[dict(i=0,j=1,s=40,u=55,n=30),dict(i=2,j=3,s=65,u=60,n=28)];pt[1][55:85]=pt[0][40:70];pt[3][60:88]=pt[2][65:93];sig=list(range(83));rng.shuffle(sig);ct=literal(m,pt,sig)
  assert ct==encode(m,pt,sig)and literal_inverse(m,ct,sig)==pt
  o=solve(m,ct,h,30,256,supplied=sig);assert o['count_exact']and o['key_count']==1 and o['witnesses'][0]['text']==pt
  p=G/f'controls/full{i}.json';write(p,dict(member=m,plaintext=pt,naming=sig,ciphertext=ct,passages=h));full.append(dict(case=i,exact_characters=sum(L),key_count=1,artifact=pin(p),seconds=o['seconds']))
 base=read(ROOT/full[0]['artifact']['path']);m=base['member'];sig=base['naming'];pt=base['plaintext'];ct=base['ciphertext'];h=base['passages']
 for kind in ['altered_source_copy','wrong_alignment','contradictory_crib','wrong_emission']:
  bad=copy.deepcopy(ct);hh=copy.deepcopy(h);crib=None
  if kind=='altered_source_copy':
   mutated=copy.deepcopy(pt);mutated[1][60]=(mutated[1][60]+1)%27;bad=literal(m,mutated,sig);assert literal_inverse(m,bad,sig)==mutated and not copies_hold(mutated,hh);proof='Supplied naming uniquely decodes legal modified packet; the two declared source copies disagree at offset5.'
  elif kind=='wrong_alignment':
   hh[0]['u']+=1;assert not copies_hold(pt,hh);proof='Unique supplied-key inverse violates shifted source-copy relation.'
  elif kind=='contradictory_crib':
   crib=[[-1]*len(row)for row in pt];crib[0][5]=(pt[0][5]+1)%27;assert crib[0][5]!=literal_inverse(m,ct,sig)[0][5];proof='Supplied key fixes rank at0,5; contradictory rank crib has no legal witness.'
  else:
   options=[y for y in range(83)if y!=ct[0][0]];bad[0][0]=next(y for y in options if literal_inverse(m,[[y]],sig)is None);assert literal_inverse(m,bad,sig)is None;proof='At reset supplied key maps first glyph outside frozen bank.'
  # Premise certificate is saved before solving, per1095 rule.
  fp=R/f'FAULT_PREMISE_{kind}_1115.json';write(fp,dict(kind=kind,proof=proof,supplied_key=True,premise_proved_before_call=True))
  o=solve(m,bad,hh,30,256,supplied=sig,crib=crib);assert o['count_exact']and o['key_count']==0,(kind,o['status']);faults.append(dict(kind=kind,EMPTY=True,premise=pin(fp),seconds=o['seconds']))
 # Full-size passage-off price observation, same exact1105 family, no source-copy premise.
 o=solve(m,ct,[],cap=10,limit=256,passage_off=True);write(G/'controls/full_passage_off.json',o)
 write(R/'CONTROLS1115.json',dict(status='PASS',soundness=pin(R/'SOUNDNESS1115.md'),reduced=reduced,full=full,faults=faults,passage_off_reduced=mutants,passage_off_full={k:v for k,v in o.items()if k!='witnesses'},disagreements=0,exact_full_characters=4*sum(L),exhaustive_namings=sum(x['oracle']['namings']for x in reduced),source_tick_words=sum(x['oracle']['source_words']for x in reduced)))
 clock('stage1_controls_complete',reduced=12,full=4,faults=4);checkpoint('stage1 exact passage solver soundness and controls')
if __name__=='__main__':main()

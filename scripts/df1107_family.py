"""Synthetic family qualification, strict-null adapter, and frozen price pilot."""
from df1107_independent import *
import ctypes,copy,csv,math
import numpy as np
L=[98,102,117,101,136,123,118,119,113]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8]and j in[4,6,7,8]else 5
TREE=[(i,j,fork(i,j))for i in range(9)for j in range(i+1,9)]
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def pattern(x):
 seen={};return [seen.setdefault(v,len(seen))for v in x]
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
 assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def strict_null(parent,seed):
 # Pinned1084null law, with the detector compiled into our own ignored directory.
 return _make_null(None,parent,seed,truth=None)
def init_null():
 global _make_null
 ns=dict(globals());defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},ns)
 defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns);_make_null=ns['make_null']
def build():
 for extra,dest in [(['-dynamiclib'],G/'native.dylib'),([],G/'native')]:
  subprocess.run(['clang++','-O3','-std=c++17',*extra,str(ROOT/'scripts/df1107_native.cpp'),'-o',str(dest)],check=True)
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
class Native:
 def __init__(self):
  self.fn=ctypes.CDLL(str(G/'native.dylib')).df1107_check;self.fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,*([ctypes.c_int]*6),ctypes.c_void_p]
 def check(self,m,packet,tier=2):
  flat=np.array(sum(packet,[]),dtype=np.int32);lens=np.array(list(map(len,packet)),dtype=np.int32);out=np.zeros(10,dtype=np.int32)
  before=time.perf_counter();self.fn(flat.ctypes.data,lens.ctypes.data,len(packet),m['m'],m['s'],m['k'],int(m['arm']=='U'),tier,out.ctypes.data);seconds=time.perf_counter()-before
  return dict(zip(['tier','g','b1','t1','b2','t2','n1','n2','rounds','naming_sum'],map(int,out)),seconds=seconds)
def synthetic(model,seed):
 """Random source with exactly933fork/mask constraints, no prose or Eye cells.

 All49leading action classes of E1/W1 agree, so unequal source letters at
 mask gaps alter outputs while preserving the common deck state afterwards.
 A single source-node choice controls every member of its shared reset prefix.
 """
 rng=random.Random(seed);n=model['n'];deck=list(range(n));rng.shuffle(deck)
 texts=[[]for _ in L];cards=[deck[:]for _ in L];packet=[[]for _ in L]
 for t in range(max(L)):
  parent=list(range(9))
  def root(i):
   while parent[i]!=i:i=parent[i]
   return i
  for i,j,f in TREE:
   if t<f:parent[root(i)]=root(j)
  if t<49 and MASK[t]:parent[root(0)]=root(1)
  groups=collections.defaultdict(list)
  for b,length in enumerate(L):
   if t<length:groups[root(b)].append(b)
  parity=rng.randrange(2);chosen={};emitted={}
  # E1 and W1 are class-synchronous throughout first49.
  for group in sorted(groups.values(),key=lambda z:min(z)):
   candidates=list(range(27));rng.shuffle(candidates);selected=None
   for a in candidates:
    if t<49 and any(b in [0,1]for b in group)and a%2!=parity:continue
    vals={b:cards[b][model['bank'][a]]for b in group}
    if any(packet[b]and vals[b]==packet[b][-1]for b in group):continue
    if any(t==f and i in group and j in emitted and vals[i]==emitted[j]or t==f and j in group and i in emitted and vals[j]==emitted[i]for i,j,f in TREE):continue
    if t<49 and not MASK[t]and any(b in[0,1]for b in group):
     b=next(b for b in group if b in[0,1]);other=1-b
     if other in emitted and vals[b]==emitted[other]:continue
    selected=a;break
   assert selected is not None,('SOURCE_CONSTRAINT_NO_SUPPORT',model,seed,t,group)
   a=selected
   for b in group:
    texts[b].append(a);g=cards[b][model['bank'][a]];packet[b].append(g);emitted[b]=g
    updated=[]
    for x in range(n):
     z=(x+1)%n
     if a%2:z=model['q']if z==model['p']else model['p']if z==model['q']else z
     updated.append(cards[b][z])
    cards[b]=updated
 assert physical_encrypt(model,texts,deck)==packet
 assert all(lcp(packet[i],packet[j])==f for i,j,f in TREE)
 assert [a==b for a,b in zip(packet[0][:49],packet[1][:49])]==MASK
 assert not any(a==b for row in packet for a,b in zip(row,row[1:]))
 return dict(seed=seed,model=model,plaintext=texts,naming=deck,ciphertext=packet,source_law='Uniform shuffled local source-letter choices constrained only by933forks,49mask,class-synchronous E1/W1 leading49,and no adjacent output doubles. Synthetic, not language-gate source.')
def packet_text(packet):return str(len(packet))+'\n'+'\n'.join(str(len(row))+' '+' '.join(map(str,row))for row in packet)+'\n'
def allmembers():return [(m,s,k)for m in range(1,83)for s in range(83)for k in range(1,42)]
def canon(m,s,k,n):
 if k>n//2:return m,(s-k)%n,n-k
 return m,s,k
def quotient_controls():
 checked=0
 for n in[7,8,9]:
  for p in range(n):
   for q in range(p+1,n):
    for m in range(1,n):
     if math.gcd(m,n)!=1:continue
     for s in range(n):
      m1,s1,k1=canon(m,(s-p)%n,(q-p)%n,n);m2,s2,k2=canon(m,(s-q)%n,(p-q)%n,n)
      # Even-n half-turn has an extra stabilizer; our odd83family has none.
      if n%2 or k1!=n//2:assert(m1,s1,k1)==(m2,s2,k2)
      A=min(3,n);deck=list(range(n));random.Random(1107209000+checked).shuffle(deck);text=[[a%A for a in range(12)]]
      original=dict(n=n,A=A,bank=[(m*a+s)%n for a in range(A)],p=p,q=q,arm='P')
      normalized=dict(n=n,A=A,bank=[(m*a+s1)%n for a in range(A)],p=0,q=k1,arm='P')
      shift=(s-s1)%n;translated=[deck[(x+shift)%n]for x in range(n)]
      assert physical_encrypt(original,text,deck)==physical_encrypt(normalized,text,translated)
      checked+=1
 return checked

def main():
 clock('stage2_before');assert read(R/'REDTEAM1107.json')['status']=='REDTEAM_AGREES';build();init_null();native=Native()
 members=allmembers();sample=random.Random(1107201000).sample(range(len(members)),math.ceil(len(members)*.01))
 write(R/'PILOT_FREEZE1107.json',dict(family_count=len(members),sample_seed=1107201000,sample_ids=sample,packet_rule='First of8synthetic controls and its four strict1084nulls, evaluated for every sampled member in both arms; fixed before any pilot packet. Forced tierB timings recorded separately on the same sample to avoid relying on tierAsurvivor count.',member_controls_seeds=[1107200000+i for i in range(8)],null_seeds=[1107205000+i for i in range(4)],Eye_read=False))
 q=quotient_controls();controls=[];rng=random.Random(1107200000)
 choices=[(1,0,1),(82,82,41),(1,37,41),(41,13,1)]+[rng.choice(members)for _ in range(4)]
 for i,(m,s,k)in enumerate(choices):
  model=member(m,s,k,'P');x=synthetic(model,1107200000+i);packet=x['ciphertext'];p=G/f'control{i}.json';write(p,x);checks=[]
  null,cert=strict_null(packet,1107204000+i);write(G/f'control{i}_null.json',dict(ciphertext=null,certificate=cert))
  for arm in['P','U']:
   mm=member(m,s,k,arm);a=native.check(mm,packet,1);b=native.check(mm,packet,2);ind=Domains(mm,packet).solve();assert a['tier']==b['tier']==0 and ind['status']=='OPEN',(model,a,b,ind)
   assert tier_a(mm,packet)['status']=='OPEN';na=native.check(mm,null,1);nb=native.check(mm,null,2)
   checks.append(dict(arm=arm,tierA=a,tierB=b,independent_status=ind['status'],null_tierA=na,null_tierB=nb))
  controls.append(dict(i=i,model=model,input=pin(p),strict_null=pin(G/f'control{i}_null.json'),checks=checks))
 # Native/Python equivalence on reduced analogues is tested through full83embeddings
 # below; reduced tierAitself is checked against the Stage1checker and exact census.
 reduced=[]
 for row in read(R/'REDTEAM_CONTROLS1107.json')['reduced']:
  x=read(ROOT/row['artifact']['path']);a=tier_a(x['model'],x['packet']);b=Domains(x['model'],x['packet']).solve();assert a['status']=='OPEN'and b['status']=='OPEN';reduced.append(dict(case=row['case'],tierA=a['status'],tierB=b['status']))
 for fault in read(R/'REDTEAM_CONTROLS1107.json')['faults']:
  a=tier_a(fault['model'],fault['packet']);b=Domains(fault['model'],fault['packet']).solve();assert a['status']!='EMPTY'or b['status']=='EMPTY';reduced.append(dict(fault=True,tierA=a['status'],tierB=b['status']))
 write(R/'FAMILY_CONTROLS1107.json',dict(status='PASS',quotient_physical_checks=q,members=controls,reduced_tierA_sound=reduced))
 parent=read(G/'control0.json')['ciphertext'];packets=[parent]
 for i in range(4):
  null,cert=strict_null(parent,1107205000+i);packets.append(null);write(G/f'pilot_null{i}.json',dict(ciphertext=null,certificate=cert))
 # Every sample member is priced with all four nulls, even when its parent dies.
 totals=[];forced=[];rows=[]
 for pi,packet in enumerate(packets):
  start=time.perf_counter();records=[]
  for idx in sample:
   m,s,k=members[idx]
   for arm in ['P','U']:
    model=member(m,s,k,arm);a=native.check(model,packet,1);b=native.check(model,packet,2) # forced tierBupper price sample
    records.append(dict(id=idx,arm=arm,tierA=a,tierB=b))
  elapsed=time.perf_counter()-start;totals.append(elapsed);forced.extend(r['tierB']['seconds']for r in records)
  write(G/f'price{pi}.json',records);rows.append(dict(packet=pi,calls=len(records),wall_seconds=elapsed,tierA_deaths=sum(r['tierA']['tier']!=0 for r in records),tierB_deaths=sum(r['tierB']['tier']!=0 for r in records),artifact=pin(G/f'price{pi}.json')))
  clock('stage2_price_packet',packet=pi,seconds=elapsed)
 forecast=sum(totals)/len(sample)*len(members)/2
 # Includes allfournulls and forcedtierBfor every member;25%forecast contingency.
 price=forecast*1.25
 write(R/'PRICE1107.json',dict(rows=rows,sample_size=len(sample),sample_fraction=len(sample)/len(members),forced_tierB_mean_seconds=sum(forced)/len(forced),forced_tierB_max_seconds=max(forced),serial_sample_seconds=sum(totals),two_worker_forecast_seconds=forecast,contingency=1.25,price_seconds=price,limit_seconds=4500,full_family_fits=price<=4500,scope='Synthetic runtime forecast, not a worst-case bound. All5packets run both tiers for allsamplemembers; actualsweep runs nulls only for Eye-openmembers. No Eye read.'))
 if price<=4500:selected=list(range(len(members)));rule='ALL279046geometrymembers'
 else:
  # Predeclared stratification: equal deterministic fraction per(m,k), uniformly spaced s with seeded phase.
  count=max(1,min(83,int(83*4200/price)));selected=[]
  for idx,(m,s,k)in enumerate(members):
   phase=(m*17+k*31)%83
   if (s-phase)%83 in {int(j*83/count)for j in range(count)}:selected.append(idx)
  rule=f'PRICE_WALL: {count}of83sper(m,k), floor(j*83/count) translated by (17m+31k)mod83; no Eye conditioning'
  write(R/'REQUEST_DRAFT_1107_READY.json',dict(remainder_members=len(members)-len(selected),estimated_two_worker_seconds=price*(1-len(selected)/len(members)),within48h=price<172800,rule=rule,scope='Remainder exactlegality sweep under same frozen settings; no decoding authorization.'))
 write(G/'members.txt','') if False else None
 (G/'members.txt').write_text(''.join(f'{idx} {members[idx][0]} {members[idx][1]} {members[idx][2]}\n'for idx in selected))
 write(R/'DECKFAMILY1107.json',dict(status='FROZEN_BEFORE_FRESH_EYE_READ',family_count=len(members),arms=['P','U'],arm_member_calls=2*len(selected),selected_members=len(selected),selection_rule=rule,m_range=[1,82],s_range=[0,82],k_range=[1,41],n=83,A=27,bank='(m*a+s)mod83',actions='C and(0 k)composedC',armP='source-rank parity',armU='Either action independently at every step; relaxation of every fixed27bit map.',quotient='Translations conjugate CtoC. Normalize unordered endpoints by p->0, then choose k in1..41using the alternative endpoint:q->0 maps(m,s,k)to(m,s-k,83-k). This is endpoint choice under translation, not a reflection quotient. No source relabelling quotient used.',tierA='Forward exact unary origin reachability, disjoint sameglyph pairs or empty sameglyph intersection; observation orderbody-major. Equalopening nodes counted once by tierBtrie.',tierB='Full origin/source/action/naming local fixed point with exact allmatchingedge support; EMPTY proves impossibility, OPEN is a necessary relaxation only.',implementation=[pin(ROOT/'scripts/df1107_independent.py'),pin(ROOT/'scripts/df1107_native.cpp'),pin(G/'native'),pin(G/'native.dylib')],member_list=pin(G/'members.txt'),controls=pin(R/'FAMILY_CONTROLS1107.json'),price=pin(R/'PRICE1107.json'),Eye_null_seeds=[1107300000+i for i in range(4)],death_sample_seed=1107301000,death_sample_size=500,independent_rechecks='AllEyeOPENfullfixedpoints and500uniformlysampleddeaths,plus direct independent replayofeverytierAcertificate.',null_rule='POWEREDiffatleast3of4strict1084nullsdie. Nullsdyingalikeislegalitysharedwithnull law,not evidence.',gate='OnlyarmPEyeOPENandPOWERED: rankfewestopeningpairs,atmost2members; firstmemberexposedtrueleafcap60s,ownerfresh4casegatebeforeoneEye tree. UOPENalonecannottriggergate.',owner_rule=read(R/'PINS1107.json')['owner_rule_sha256']))
 clock('stage2_complete',family=len(members),selected=len(selected),price_seconds=price);checkpoint('stage 2 frozen family and synthetic price')
if __name__=='__main__':main()

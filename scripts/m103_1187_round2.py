"""Second proposal round: six new mechanics, finite affine naming price.

This separately frozen round never replaces the fourteen S83 models. The
restricted affine naming makes exact complete legality measurable; its much
smaller paid count predicts rigidity, which is tested rather than hidden.
"""
from m103_1187_models import *
ROUND={'SOW_RETURN':('mancala player','Collect the chosen pit, then sow counterclockwise, skipping the store pit on the return lap.'),'ROUTE_RELEASE':('railway signalman','Release both neighbouring route locks, then set the requested track switch.'),'CABLE_TUCK':('cable knitter','A letter picks a strand and tucks it to the far side of the four-strand cable.'),'GRAIN_RETURN':('sandpile modeller','Add at a selected site; threshold-two topplings send one grain left with an open left sink.'),'SPELL_SUSTAIN':('Noita wand builder','Letter class rearms one recharge timer while only its left neighbour decays; the third timer holds.'),'DUPLEX_ECHO':('telegraph engineer','Remember two emitted residues modulo7; shift their order on even source ranks.')}
BASE={'SOW_RETURN':'SOW15','ROUTE_RELEASE':'INTERLOCK16','CABLE_TUCK':'CABLE24','GRAIN_RETURN':'AVALANCHE16','SPELL_SUSTAIN':'RECHARGE27','DUPLEX_ECHO':'ECHO49'}

def step(name,s,a):
 if name=='SOW_RETURN':
  p=list(sowstates()[s]);j=a%3;n=p[j];p[j]=0
  for k in range(n):p[(j-k-1)%3]+=1
  return sowstates().index(tuple(p))
 if name=='ROUTE_RELEASE':
  j=a%4;return (s&~(1<<((j+1)%4))&~(1<<((j-1)%4)))|(1<<j)
 if name=='CABLE_TUCK':
  p=list(cablestates()[s]);j=a%4;p.append(p.pop(j));return cablestates().index(tuple(p))
 if name=='GRAIN_RETURN':
  p=[s>>j&1 for j in range(4)];p[a%4]+=1
  for j in reversed(range(4)):
   while p[j]>=2:
    p[j]-=2
    if j:p[j-1]+=1
  return sum(v<<j for j,v in enumerate(p))
 if name=='SPELL_SUSTAIN':
  p=[s//3**j%3 for j in range(3)];j=a%3;p[(j-1)%3]=max(0,p[(j-1)%3]-1);p[j]=2;return sum(v*3**j for j,v in enumerate(p))
 if name=='DUPLEX_ECHO':
  u,v=divmod(s,7);z=emission('ECHO49',s,a)%7;return 7*z+v if a%2==0 else 7*v+z
 raise KeyError(name)
@lru_cache(None)
def rtable(name):
 base=BASE[name];return [[emission(base,s,a) for a in range(27)] for s in range(FINITE[base])],[[step(name,s,a) for a in range(27)] for s in range(FINITE[base])]

def emit(name,key,pt):
 u,v=key;T,N=rtable(name);out=[]
 for b,row in enumerate(pt):
  state=0;r=[]
  for t,a in enumerate(row):
   if reset(b,t):state=0
   z=T[state][a];state=N[state][a];z=z if t<49 else chart(b)[z];r.append((u*z+v)%83)
  out.append(r)
 return out

def decode(name,ct,crib=None,supplied=None):
 tick=time.monotonic();T,N=rtable(name);inverses=[{z:a for a,z in enumerate(row)} for row in T];out=[];tested=0;lastsurvive=0;best=None;deaths=[]
 for u,v in ([supplied] if supplied else itertools.product(range(1,83),range(83))):
  ui=pow(u,-1,83);texts=[];cell=0;good=True
  for b,row in enumerate(ct):
   state=0;p=[];ci=[chart(b).index(z) for z in range(83)]
   for t,g in enumerate(row):
    cell+=1
    if reset(b,t):state=0
    z=ui*(g-v)%83;z=z if t<49 else ci[z];a=inverses[state].get(z)
    if a is None or (crib is not None and t<len(crib[b]) and crib[b][t] is not None and a!=crib[b][t]):good=False;break
    p.append(a);state=N[state][a]
   texts.append(p)
   if not good:break
  tested+=1
  if good:
   assert emit(name,(u,v),texts)==ct;out.append(dict(key=[u,v],plaintext=texts));lastsurvive=sum(map(len,ct));best=out[-1];break
  deaths.append(cell)
  if cell-1>lastsurvive:lastsurvive=cell-1;best=dict(key=[u,v],prefix_cells=cell-1)
 return dict(status='SAT' if out else 'UNSAT',seconds=time.monotonic()-tick,tested_keys=tested,witnesses=out,first_death_cell=None if out else max(deaths),survival_through=lastsurvive,boundary_key=best,exact_enumeration=True)

def freeze():
 bits=math.log2(82*83);rows=[]
 for name,(persona,mechanism) in ROUND.items():rows.append(dict(name=name,persona=persona,mechanism=mechanism,mechanical_bits=0,naming_bits=bits,key_count='82*83',text_dependency='Persistentletter-updatedmechanics,orciphertexttworesiduehistory,before49',expected_random_survivor_log2_upper={str(n):bits+n*math.log2(27/83) for n in (49,1027)},legality='Enumerateall6806affinenamings;deterministicinversepath;maximum firstinvalidcellovereverykeyisexactfirstdeath. No greedyUNSAT.',decode_test='FullsuppliedkeyandNH24ifA3median>=255; otherwiseRIGID',novelty='Freshmechanicalrule,creditedextensionofinitialpersona;no broadnovelaxisclaim',model_class='RestrictedaffineS83subclass,newproposalnotwideninganyforbiddenmodel'))
 write(R/'ROUND2_FREEZE1187.json',dict(rows=rows,models=pin('scripts/m103_1187_round2.py'),A1='Literalpublicfactcontractwitness,12spositivebuilder',A2='sameCOPYCORE1169eightpairedplantsnulls',A2c='same100ENA27and100FIA30columnbands',A3='8iid8openingconditioned,all6806keys exactfirstdeath;60sreachablecap/call, fullkeycontrols;RIGIDifmedian<255',seeds='1187670000+1000design+sample andopening+100',scope='Leftover(c)prospective secondround;affinenamingrestrictioncharged,notpresentedasrepairtoS83models'))
 checkpoint('leftover second round six mechanical proposals and complete affine legality freeze')
if __name__=='__main__':freeze()

"""Independent puzzle key replay and frozen input/column conformance audit."""
from cb1183_common import *
from cb1183_reference import encrypt,public_charts
from cb1183_pindependent import replay

def main():
 rows=[];chars=0
 for p in sorted((G/'outputs').glob('*.json')):
  z=read(p)
  if not isinstance(z,dict)or z.get('status')!='SAT'or not all(k in z for k in ('key','sigma','plaintext')):continue
  ip=G/f'inputs/{p.stem}.json'
  assert ip.exists(),p
  x=read(ip);ct=x['ct'];name=x['name'];pt=z['plaintext']
  assert len(pt)==len(ct)==9 and list(map(len,pt))==list(map(len,ct))
  got=encrypt(pt,z['key'],z['sigma'],public_charts())if name=='TOFFOLI19'else replay(name,z['key'],z['sigma'],pt)
  assert got==ct,(p,'REPLAY_FAILED');chars+=sum(map(len,pt));rows.append(dict(output=pin(p),consumer=name,cells=sum(map(len,pt)),independent_reencryption=True))
 write(R/'REPLAY1183.json',dict(status='PASS',returned_keys=len(rows),characters=chars,rows=rows))
 # Independently count columns from explicit pair and public block predicates.
 from cb1183_column import statistic,random_packet,design
 cc,neq,ep,forced=design();checks=[]
 for seed in range(1183607000,1183607020):
  ct=random_packet(seed);k=n=0
  for i in range(9):
   for j in range(i+1,9):
    first=fork(i,j)
    for t in range(49):
     opening=(t<first);mask=(i,j)==(0,1)and MASK[t]
     if t<=first or opening or mask:continue
     k+=int(ct[i][t]==ct[j][t]);n+=1
  a=statistic(ct);assert k==a['K']and n==a['pair_cells'];checks.append(dict(seed=seed,K=k,pair_cells=n))
 menucheck={}
 if(R/'MENU1183.json').exists():
  from cb1183_beam import full_relation
  eye=read(G/'inputs/eye_once.json')['ciphertext']
  for bank in ['real','decoy','parent0','parent1']:
   ct=eye if bank in ('real','decoy')else read(G/f'outputs/parent_{1183300000+int(bank[-1])}.json')['ciphertext']
   es=read(G/f'menu/{bank}.json');assert all(full_relation(e['prefixes'],ct)for e in es)
   menucheck[bank]=dict(entries=len(es),full_relation=True)
 write(R/'VERIFICATION1183.json',dict(independent_column_checks=checks,menu_column_checks=menucheck,statistic_definitions_agree=True))
if __name__=='__main__':main()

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
 assert (R/'DEV_SEALS1183.json').exists() and (R/'POWER1183.json').exists()
 from cb1183_tfilter import Prefilter
 ranks=[]
 for seed in [1183100000,1183100001]:
  a=read(G/f'answers/plant_{seed}.json');from cb1183_plants import generate
  regenerated_ct,regenerated_answer=generate(seed);assert regenerated_answer==a
  b=read(G/f'outputs/dev_{seed}.beam.json');raw=b['raw_beam'];truth=[''.join(ABC[x]for x in row[:12])for row in a['plaintext']]
  def proj(rows,n):return tuple(s[:min(n,OPEN[i])]for i,s in enumerate(rows))
  pf=Prefilter(a['ciphertext']);true=pf.run([row[:12]for row in a['plaintext']]);wrong=[row[:12]for row in a['plaintext']];wrong[1][0]=(wrong[0][0]+1)%27;bad=pf.run(wrong);assert true['status']=='PASS'and bad['status']=='UNSAT'
  ranks.append(dict(seed=seed,true_full12_rank=next((i+1 for i,e in enumerate(raw)if e['prefixes']==truth),None),true_C12_projection_rank=next((i+1 for i,e in enumerate(raw)if proj(e['prefixes'],12)==proj(truth,12)),None),true_C8_projection_rank=next((i+1 for i,e in enumerate(raw)if proj(e['prefixes'],8)==proj(truth,8)),None),seed_replayed=True,true_prefilter=true['status'],wrong_prefilter=bad['status']))
 write(R/'VERIFICATION1183.json',dict(independent_column_checks=checks,menu_column_checks=menucheck,statistic_definitions_agree=True,dev_projected_truth_ranks=ranks,post_seal_diagnostic_only=True))
if __name__=='__main__':main()

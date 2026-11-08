"""Only exposed synthetic1196 returns; no Eye or fresh gate answers."""
from rg1199_selector import *
def main():
 old=ROOT/'generated/pm1196';rows=[]
 pairs=[('exposed_r3_0','retry_R_r3_0')]+[(f'tail_{w}_{i}',f'tail_{w}_{i}')for w in range(5)for i in range(2)]
 for atag,otag in pairs:
  a=read(old/f'answers/{atag}.json');o=read(old/f'outputs/{otag}.json');q,s=select(o,a['config'],a['ciphertext'])
  before=sum(x==y for x,y in zip(sum(o['plaintext'],[]),sum(a['plaintext'],[])));after=sum(x==y for x,y in zip(sum(q['plaintext'],[]),sum(a['plaintext'],[])))
  rows.append(dict(tag=otag,before=before,after=after,selection=s,exact_outputs_unchanged=before!=1027 or q['plaintext']==o['plaintext']))
 controls=[]
 for i in range(4):
  rng=random.Random(1199101000+i);cfg=config(3);k,sig=draw(1199101000+i,cfg);k['power']=1;pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=encode(cfg,k,sig,pt)
  o=dict(status='SAT',key={k:v for k,v in k.items()if k!='tau'},tau=k['tau'],sigma=sig,plaintext=pt);q,s=select(o,cfg,ct);controls.append(dict(case=i,selection=s))
 passed=all(x['after']>=1007 and x['exact_outputs_unchanged']for x in rows)
 write(R/'DEVELOPMENT1199.json',dict(status='PASS'if passed else'FAIL',historical_sealed_returns=11,rows=rows,nine_exact_unchanged=all(x['exact_outputs_unchanged']for x in rows),uniform_random_report_only=controls,random_reflections_chosen=sum(x['selection']['selected']=='reflection'for x in controls),no_gate_credit=True,repair_count=0))
 assert passed
if __name__=='__main__':main()

"""Evaluator-side fresh packet export. Solver inputs contain no hidden answers."""
from mf1188_common import *
from mf1188_source import plant
from mf1188_null import parent_null
def main():
 x=read(sys.argv[1]);rows=[];books=read(R/'SOURCES1188.json')['books'];stage=x['stage'];name=x['host'];rung=x.get('rung');count=4 if stage=='gate' else 2;idx=2
 for i in range(count):
  seed=(1188400000+i) if stage=='gate' else (1188200000+idx+i);nullseed=(1188450000+i) if stage=='gate' else (1188250000+idx+i);book=books[4+i if stage=='gate' else idx+i]['book'];tag=f'{stage}_{name}_{i}';p=plant(name,seed,book,tag);a=read(ROOT/p['answer']['path']);nu=parent_null(a['ciphertext'],nullseed);assert nu['status']=='PASS',nu;np=G/f'inputs/{tag}_null.json';write(np,nu)
  rr=dict(host=name,case=i,packet=p,null=pin(np),seed=seed,null_seed=nullseed,specs={})
  for rung0 in ([rung] if stage=='gate' else ['C12','C8','R']):
   cr=None if rung0=='R' else [[v if t<(12 if rung0=='C12' else 8) else -1 for t,v in enumerate(row)] for row in a['plaintext']]
   specs={}
   for kind,ct in [('plant',a['ciphertext']),('null',nu['ciphertext'])]:
    ip=G/f'inputs/{tag}_{rung0}_{kind}_spec.json';write(ip,dict(model=a['model'],ct=ct,crib=cr,lookahead=x['L']));specs[kind]=pin(ip)
   rr['specs'][rung0]=specs
  rows.append(rr)
 write(sys.argv[2],dict(rows=rows,before_solving=True,answers_closed_to_solver=True,procedural_separation='Builder/evaluator opens answers; compiled solver receives exported ciphertext/config/authorizedcrib only. No OS-level blinding claim.'))
if __name__=='__main__':main()

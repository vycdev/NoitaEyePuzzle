"""Evaluator-side fresh gate generation after GATE_FREEZE1191."""
from pp1191_common import *
from pp1191_source import plant
from pp1191_null import parent_null

def main():
 x=read(sys.argv[1]);rows=[];books=read(R/'SOURCES1191.json')['books']
 for i in range(4):
  p=plant('LP',1191400000+i,books[i]['book'],f'gate_{i}');a=read(ROOT/p['answer']['path']);nu=parent_null(a['ciphertext'],1191450000+i);assert nu['status']=='PASS',nu
  np=G/f'inputs/gate_{i}_null.json';write(np,nu);cr=None if x['rung']=='R' else [[v if t<12 else -1 for t,v in enumerate(row)] for row in a['plaintext']];specs={}
  for kind,ct in [('plant',a['ciphertext']),('null',nu['ciphertext'])]:
   ip=G/f'inputs/gate_{i}_{kind}_spec.json';write(ip,dict(model=a['model'],ct=ct,crib=cr,engine=x['engine'],lookahead=2));specs[kind]=pin(ip)
  rows.append(dict(case=i,packet=p,null=pin(np),specs=specs,seed=1191400000+i,null_seed=1191450000+i))
 write(sys.argv[2],dict(rows=rows,before_solving=True,procedural_separation='Separate builder/evaluator files and solver export; same executor, no independent-evaluator or OS-blinding claim.'))
if __name__=='__main__':main()

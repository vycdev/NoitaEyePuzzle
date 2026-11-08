from nf1192_common import *
from nf1192_source import plant
from nf1192_null import parent_null
from nf1192_controls import crib_for
if __name__=='__main__':
 x=read(sys.argv[1]);rows=[];books=read(R/'SOURCES1192.json')['books']
 for i in range(4):
  p=plant('LP',1192400000+i,books[i]['book'],f'gate_{i}');a=read(ROOT/p['answer']['path']);nu=parent_null(a['ciphertext'],1192450000+i);assert nu['status']=='PASS';np=G/f'inputs/gate_{i}_null_packet.json';write(np,nu);specs={}
  for kind,ct in [('plant',a['ciphertext']),('null',nu['ciphertext'])]:
   ip=G/f'inputs/gate_{i}_{kind}_spec.json';write(ip,dict(model=a['model'],ct=ct,crib=crib_for(a['plaintext'],x['rung']),engine=x['engine'],lookahead=2));specs[kind]=pin(ip)
  rows.append(dict(case=i,packet=p,null=pin(np),specs=specs,seed=1192400000+i,null_seed=1192450000+i))
 write(sys.argv[2],dict(rows=rows,before_solving=True,procedural_separation='Separate builder/answer/spec/output files with sealing before grading; same executor, no independent evaluator or OS-blinding claim.'))

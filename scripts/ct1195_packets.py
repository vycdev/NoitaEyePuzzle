"""Generate reserved synthetic controls; export inputs separately from answers."""
from ct1195_common import *
from ct1195_source import plant
from ct1195_null import parent_null
from ct1195_menu import decoy,key
from ct1195_controls import crib_for

def build(kind):
 books=read(R/'SOURCES1195.json')['books'];rows=[];labels=[]
 for i in range(4 if kind=='gate' else 2):
  idx=i if kind=='gate' else 4+i;seed=(1195400000 if kind=='gate' else 1195500000)+i;p=plant('LP',seed,books[idx]['book'],f'{kind}_{i}');a=read(ROOT/p['answer']['path']);specs=[]
  if kind=='gate':
   nu=parent_null(a['ciphertext'],1195450000+i);assert nu['status']=='PASS'
   for typ,ct in [('plant',a['ciphertext']),('null',nu['ciphertext'])]:
    ip=G/f'inputs/gate_{i}_{typ}_spec.json';write(ip,dict(ct=ct));specs.append(dict(kind=typ,input=pin(ip)))
   labels.append(dict(case=i,answer=p['answer']));rows.append(dict(case=i,language=books[idx]['language'],specs=specs,source=p,null_certificate=nu['certificate']))
  elif kind=='power':
   true=crib_for(a['plaintext'],'G12');seen={key(true)};entries=[]
   for z in range(63):
    cr=decoy(1195550000+1000*i+z,'G12',seen);seen.add(key(cr));entries.append(cr)
   ti=random.Random(1195560000+i).randrange(64);entries.insert(ti,true)
   for z,cr in enumerate(entries):
    ip=G/f'inputs/power_{i}_{z}_spec.json';write(ip,dict(model=a['model'],ct=a['ciphertext'],crib=cr,engine='A',lookahead=2));specs.append(pin(ip))
   labels.append(dict(case=i,true_index=ti,answer=p['answer']));rows.append(dict(case=i,language=books[idx]['language'],specs=specs,source=p))
 ap=G/f'answers/{kind}_labels.json';write(ap,dict(labels=labels));return dict(rows=rows,labels=pin(ap),before_solving=True,procedural_separation='Solver children receive input and supplied crib only. Outputs are all sealed before evaluator answers and labels are read. Filesystem secrecy is not claimed.')
if __name__=='__main__':write(sys.argv[2],build(sys.argv[1]))

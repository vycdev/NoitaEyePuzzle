"""Fresh synthetic menu-power packets, with evaluator-only true-entry labels."""
from nf1192_common import *
from nf1192_source import plant
from nf1192_menu import decoy,key
from nf1192_controls import crib_for
if __name__=='__main__':
 x=read(sys.argv[1]);books=read(R/'SOURCES1192.json')['books'];rows=[];labels=[]
 for i in range(4):
  packet=plant('LP',1192500000+i,books[4+i]['book'],f'menu_power_{i}');a=read(ROOT/packet['answer']['path']);true=crib_for(a['plaintext'],x['rung']);entries=[];seen={key(true)}
  for z in range(63):
   cr=decoy(1192550000+1000*i+z,x['rung'],seen);seen.add(key(cr));entries.append(cr)
  true_index=random.Random(1192600000+i).randrange(64);entries.insert(true_index,true);specs=[]
  for z,cr in enumerate(entries):
   ip=G/f'inputs/power_{i}_{z}_spec.json';write(ip,dict(model=a['model'],ct=a['ciphertext'],crib=cr,engine=x['engine'],lookahead=2));specs.append(pin(ip))
  rows.append(dict(case=i,packet_input=packet['input'],specs=specs,seed=1192500000+i,book=books[4+i]['book']));labels.append(dict(case=i,true_index=true_index,answer=packet['answer']))
 ap=G/'answers/menu_power_labels.json';write(ap,dict(labels=labels));write(sys.argv[2],dict(rows=rows,labels=pin(ap),before_solving=True,procedural_separation='Solver receives only a projected crib and ciphertext; all256outputs sealed before evaluator labels or answers are read.'))

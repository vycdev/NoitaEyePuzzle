import sys,json,pathlib,copy
root=pathlib.Path(__file__).parent;d=root/'generated/rebuild';sys.path.insert(0,str(d))
import oracle as o
from runner import reduce,repr_test
G=d/'generated';rows=[]
for name in ('pilot_original','pilot_fresh','pilot_bad','control_multiple'):
 x=json.loads((G/(name+'.json')).read_text());p=x['observation']
 if name=='pilot_original':assert p==o.parse(G/'tiny_n5_a2_m1_0.txt')
 else:
  seed=367000001 if name=='control_multiple' else 367000000;m=2 if name=='control_multiple' else 1
  pp,_=o.fresh(seed,4,m)
  if name=='pilot_bad':pp['known'][1]['ct'][0]=(pp['known'][1]['ct'][0]+1)%4
  assert p==pp
 keys,complete=o.enumerate_keys(p,180);assert complete and keys==x['oracle']['keys'];rows.append(x)
a=reduce(rows,[x['id'] for x in rows]);assert a==json.loads((root/'PILOT_AUDIT.json').read_text())['pilot'];assert repr_test()==json.loads((root/'ACTION_REPRESENTATIONS.json').read_text())
(root/'REBUILD.json').write_text(json.dumps({'status':'PASS','cases':len(rows),'fresh_seed_regeneration':True,'oracle_reenumeration':True,'reused_serialized_compact_outputs':True,'action_domains_regenerated':25},indent=2)+'\n')

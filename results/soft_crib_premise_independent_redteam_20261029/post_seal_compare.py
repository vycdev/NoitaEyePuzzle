#!/usr/bin/env python3
# Adapter written after independent scientific seal because predecessor encoding was embargoed.
import collections,hashlib,itertools,json,pathlib,datetime
R=pathlib.Path(__file__).parent;root=R.parent
new=json.loads((R/'generated/scientific/inventory.json').read_text());oldpath=root/'repeat_map_soft_crib_inventory_20261029/SOFT_CRIBS.json';raw=oldpath.read_bytes();old=json.loads(raw)
off={b['name']:b['offset'] for b in new['bodies']}; names=[b['name'] for b in new['bodies']]
def pos(p):return off[p[0]]+p[1]
def edge(a,b):return tuple(sorted((a,b)))
def oid(i):
 if i[0]=='P':return i
 assert i[0]=='O' and len(i)==3
 return 'opening:'+names[int(i[1])]+':'+names[int(i[2])]
def oprem(p):
 if p.startswith('opening:'):return oid(p.split(':')[1])
 kind,id=p.split(':');return id+':'+kind
errors=[]; details={}; count=0
for c,o in zip(new['cores'],old['observed_passages']):
 if (c['id'],[c['body_a'],c['start_c1'],c['end_c1']],[c['body_b'],c['other_start_c1'],c['other_end_c1']],c['map'],c['kernel'])!=(o['id'],o['a'],o['b'],o['partial_map'],o['equality_kernel']):errors.append('core:'+c['id'])
if len(new['cores'])!=len(old['observed_passages']):errors.append('core count')
for layer in ['passage','opening','combined']:
 n=new['layers'][layer];v=old[layer+'_layer']; old_edges={edge(pos(e['a']),pos(e['b'])):e for e in v['direct_edges']}; new_edges={edge(e['a'],e['b']):e for e in n['edges']}
 for k in set(old_edges)|set(new_edges):
  if k not in old_edges or k not in new_edges:errors.append(f'{layer} edge set');continue
  if sorted(map(oid,old_edges[k]['origins']))!=sorted(new_edges[k]['origins']):errors.append(f'{layer} origin {k}')
  bundles={o['id']:set(o['premises']) for o in new['origins']}
  required=set().union(*(bundles[i] for i in new_edges[k]['origins']))
  if not required <= {oprem(p) for p in old_edges[k]['premises']}:errors.append(f'{layer} direct premise {k}')
 oldclasses={tuple(sorted(map(pos,g))) for g in v['classes']};newclasses={tuple(g) for g in n['classes']}
 if oldclasses!=newclasses:errors.append(layer+' classes')
 oldpairs={edge(pos(q['a']),pos(q['b'])) for q in v['closure_pairs']};newpairs={edge(q['a'],q['b']) for q in n['closure']}
 if oldpairs!=newpairs:errors.append(layer+' closure set')
 expected={'classes':len(newclasses),'closure':len(newpairs),'direct':len(new_edges),'positions':sum(map(len,newclasses)),'rank':n['rank'],'singletons':n['singletons']}
 if expected!=v['counts']: errors.append(layer+' counts')
 for q in v['closure_pairs']:
  start,end=pos(q['a']),pos(q['b']);here=start;prem={oprem(x) for x in q['premises']}
  for a,b in q['path']:
   x,y=pos(a),pos(b);e=edge(x,y)
   if e not in old_edges or here not in e: errors.append(layer+' broken path');break
   here=y if here==x else x
   edge_prem={oprem(x) for x in old_edges[e]['premises']}
   if not edge_prem<=prem:errors.append(layer+' insufficient premise union')
  if here!=end:errors.append(layer+' path endpoint')
  count+=1
 details[layer]=expected
assert old['hypotheses_enabled'] is False and old['weight'] is None and old['hard_plaintext_constraints']==[] and all(not p['enabled'] for p in old['premises'])
res={'old_sha256':hashlib.sha256(raw).hexdigest(),'errors':errors,'counts':details,'old_witnesses_checked':count,'old_disabled_policy':'PASS','schema_differences':['new uses flat integer positions plus explicit body offsets; old uses [body,c1]','new has c0 start fields, old does not','new premise IDs reverse passage kind/id order and identify opening body pairs; old uses Oij','new stores origin premise bundles and path vertices; old stores edge-level conservative premise unions and path edges','new has explicit conditional status, body lengths and layer nested object; old has top-level layers and premise records with enabled flags','new closure paths do not include a precomputed premise union; derive a sufficient bundle per active edge at use time','new emits schedule results separately; old does not']}
(R/'POST_SEAL_COMPARISON.json').write_text(json.dumps(res,sort_keys=True,indent=2)+'\n');print(json.dumps(res,indent=2))

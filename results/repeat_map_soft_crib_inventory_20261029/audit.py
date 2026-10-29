import json,pathlib,collections,itertools,hashlib
R=pathlib.Path('results/repeat_map_soft_crib_inventory_20261029'); C=pathlib.Path('results/eye_leave_one_message_out_20261029')
o=json.loads((R/'SOFT_CRIBS.json').read_bytes()); rows=json.loads((C/'PASSAGES.json').read_bytes()); masks=json.loads((C/'MASKS.json').read_bytes()); selectors=json.loads((C/'SELECTORS.json').read_bytes()); h=json.loads(pathlib.Path('results/repeat_map_20261029/EYE_REPEAT_MAP.json').read_bytes()); data=json.loads((R/'generated/messages.bytes').read_bytes())['messages']
names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']; bodies=[data[n]['values'][1:] for n in names]
assert selectors['selectors']==['full','E1','W1','E2','W2','E3','W3','E4','W4','E5'] and len(masks)==10
assert len(o['observed_passages'])==len(rows)==18 and len({r['id'] for r in rows})==18
expected={}; pids=set()
for p,r in zip(o['observed_passages'],rows):
 i,j=r['i'],r['j']; a=bodies[i][r['start']:r['end']]; b=bodies[j][r['other_start']:r['other_end']]; assert p['id']==r['id'] and p['a']==[names[i],r['start'],r['end']] and p['b']==[names[j],r['other_start'],r['other_end']]
 pairs=set(zip(a,b)); assert sorted(map(list,pairs))==p['partial_map']==r['arrows'] and len(pairs)==len(set(a))==len(set(b)); assert p['equality_kernel']==[[x,y] for x in range(len(a)) for y in range(x+1,len(a)) if a[x]==a[y]]==[[x,y] for x in range(len(b)) for y in range(x+1,len(b)) if b[x]==b[y]]
 for k in range(len(a)):
  e=tuple(sorted(((names[i],r['start']+k),(names[j],r['other_start']+k)))); expected.setdefault(e,set()).add(r['id'])
 pids.update(('equal_input:'+r['id'],'compatible_state:'+r['id']))
assert pids.issubset({p['id'] for p in o['premises']}) and all(p['enabled'] is False for p in o['premises'])
for label in ['passage_layer','opening_layer','combined_layer']:
 g=o[label]; edges={}; adj=collections.defaultdict(set)
 for e in g['direct_edges']:
  a,b=tuple(e['a']),tuple(e['b']); key=tuple(sorted((a,b))); assert key not in edges; edges[key]=e; adj[a].add(b); adj[b].add(a)
  origins=e['origins']; assert origins==sorted(set(origins)); want=sorted({p for i in origins for p in (['equal_input:'+i,'compatible_state:'+i] if i.startswith('P') else ['opening:'+i])}); assert e['premises']==want and set(want)<={p['id'] for p in o['premises']}
 if label=='passage_layer': assert {k:set(v['origins']) for k,v in edges.items()}==expected
 unseen=set(adj); comps=[]
 while unseen:
  todo=[unseen.pop()]; comp=set(todo)
  for a in todo:
   for b in adj[a]:
    if b not in comp: comp.add(b); unseen.remove(b); todo.append(b)
  comps.append(comp)
 assert {frozenset(c) for c in comps}=={frozenset(map(tuple,c)) for c in g['classes']}
 allpairs={tuple(sorted(pair)) for comp in comps for pair in itertools.combinations(comp,2)}; got=set()
 for x in g['closure_pairs']:
  a,b=tuple(x['a']),tuple(x['b']); key=tuple(sorted((a,b))); assert key not in got; got.add(key); cur=a; premises=set()
  for u,v in x['path']:
   e=tuple(sorted((tuple(u),tuple(v)))); assert e in edges and cur in e; cur=e[1] if cur==e[0] else e[0]; premises.update(edges[e]['premises'])
  assert cur==b and sorted(premises)==x['premises'] and x['direct']==(key in edges)
 assert got==allpairs
 cnt=g['counts']; assert cnt=={'positions':sum(map(len,comps)),'classes':len(comps),'rank':sum(len(c)-1 for c in comps),'singletons':1027-sum(map(len,comps)),'direct':len(edges),'closure':len(allpairs)}
 if label=='passage_layer':
  old={frozenset((v['name'],v['position']) for v in c) for c in h['passage_only']['classes']}; assert old=={frozenset(c) for c in comps}
assert o['hypotheses_enabled'] is False and o['weight'] is None and o['hard_plaintext_constraints']==[]
(R/'INDEPENDENT_AUDIT.json').write_text(json.dumps({'status':'PASS','cores':18,'passage_direct_edges':len(expected),'historical_passage_classes_exact':True,'all_layers':'all classes, unique direct edges, all closure pairs and every path/premise checked','original_input_reads':0},indent=2)+'\n')

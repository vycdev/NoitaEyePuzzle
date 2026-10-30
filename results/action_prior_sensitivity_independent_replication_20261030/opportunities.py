import collections,json,sys
p=sys.argv[1];output=sys.argv[2];res={}; summary={};
with open(p) as f:
 for line in f:
  o=json.loads(line)['o'];l=['EN','FI'][o['lang']];
  if o['cell']=='k0' and o['reader']=='K0':
   v=summary.setdefault(l,{'unsafe_wrong_actions':0,'rejected_recipes':[0,0]});v['unsafe_wrong_actions']+=o['unsafe'];v['rejected_recipes']=[a+b for a,b in zip(v['rejected_recipes'],o['rejects'])]
  for pi,(x,y) in enumerate(o['outputs']):
   key='/'.join([l,o['cell'],o['reader'],['WRONG8','CORE8'][pi]]);v=res.setdefault(key,{'n':0,'divergent_pair_opportunities':0,'run_start_opportunities':0,'right_censored_pairs':0,'guard_activations':0});v['n']+=1;eq=[a==b for a,b in zip(x,y)];v['divergent_pair_opportunities']+=int(not all(eq[24:]));v['guard_activations']+=sum(o['guards'][pi]);prev=True
   for b in eq[24:]:
    if not b and prev:v['run_start_opportunities']+=1
    prev=b
   v['right_censored_pairs']+=int(not eq[-1])
json.dump({'by_language_cell_reader_prior':res,'factory_by_language':summary},open(output,'w'),indent=2,sort_keys=True)

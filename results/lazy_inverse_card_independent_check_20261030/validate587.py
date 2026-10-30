import json
from pathlib import Path
from finalizer587 import classify
r=Path(__file__).parent;g=r/'generated';first=g/'corrected';rebuild=g/'rebuild_fixed'
rows=json.loads((rebuild/'progress.json').read_text());assert rows['status']=='COMPLETE' and len(rows['rows'])==12
for t in range(463000000,463000012):
 a=json.loads((first/f'{t}.json').read_text());b=json.loads((rebuild/f'{t}.json').read_text());assert classify(True,a==b,a['positive_classes']) in ('COMPLETE_EMPTY','COMPLETE_POSITIVE'),t
# Independently replay serialized lazy candidates with inverse positions of
# every card, rather than the original materialized-deck replay.
pkt=json.loads((g/'n11'/'packet587000000.input.json').read_text());out=json.loads((g/'n11'/'587000000.output.json').read_text());read={(b,t) for b,row in enumerate(pkt['ciphertext']) for t in range(min(7,len(row)))}
for tr in out['trace']:
 got=[];offset=0;n=pkt['params']['n']
 for row in pkt['ciphertext']:
  pos=list(range(n));emissions=[]
  for t in range(len(row)):
   j=tr['text'][offset];offset+=1;rsite=tr['R'][j];emissions.append(pos.index(rsite))
   inv=[0]*n
   for x,y in enumerate(tr['U'][j]):inv[y]=x
   pos=[inv[x] for x in pos]
  got.append(emissions)
 adds=[]
 for b,(a,brow) in enumerate(zip(got,pkt['ciphertext'])):
  for t,(x,y) in enumerate(zip(a,brow)):
   if x!=y:
    assert (b,t) not in read;adds.append([b,t]);break
 assert adds==tr['added'];read.update(map(tuple,adds))
# Initial constraint-size decomposition is valid for both N11 models.
n11=json.loads((r/'N11.json').read_text())
for row in n11['rows']:
 for v in (row['initial_size'],row['final_size']):
  assert v['variables']==1278+2*v['path_steps']
  assert v['constraints']==1403+2*v['path_steps']+v['enforced_reads']
result={'status':'AGREES','tiny_cases':12,'positive_occurrences':sum(x['positive_classes'] for x in rows['rows']),'empty_cases':sum(x['positive_classes']==0 for x in rows['rows']),'matching_masses_posteriors_centres':12,'fresh_directory_rebuild':True,'trace_refinements_replayed':len(out['trace']),'n11_model_accounting_consistent':True,'caveat':'Both finite representations share the legal-key traversal and independent nine-body source scorer; they use different state propagation and independently written key-weight formulas.'}
(r/'VALIDATION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result))

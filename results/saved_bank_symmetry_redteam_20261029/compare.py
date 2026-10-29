"""Post-seal comparison; never modifies the sealed prediction output."""
import json,hashlib,collections,pathlib
D=pathlib.Path('results/saved_bank_symmetry_redteam_20261029'); old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/saved_bank_symmetry_census_20261029')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
seal=json.loads((D/'generated/full.jsonl.seal.json').read_text());assert digest(D/'generated/full.jsonl')==seal['sha256']
source=old/'generated/predictions.jsonl'; manifest=json.loads(pathlib.Path('results/saved_bank_symmetry_census_20261029/GENERATED_MANIFEST.json').read_text());assert digest(source)==manifest['files'][0]['sha256']
def kid(x):return (x['id'],x['language'],x['stage'],x['trial'],*x['pair'],x['offset'],x['start'],x['length'])
def ko(x):
 a,b,s,t,n=x['run'];return (x['id'],x['language'],x['stage'],x['trial'],a,b,t-s,s,n)
new={}; packets=[]
with (D/'generated/full.jsonl').open() as f:
 for line in f:
  x=json.loads(line)
  if x['type']=='packet':
   packets.append(x['identity'])
   for r in x['runs']:
    k=kid(r);assert k not in new;new[k]=r
olds=[json.loads(l) for l in source.open()]; historic={ko(x):x for x in olds};assert len(historic)==len(olds)
partial=olds[4599-1]; terminal=(partial['id'],partial['language'],partial['stage'],partial['trial']);prefix={ko(x) for x in olds[:4599] if (x['id'],x['language'],x['stage'],x['trial'])!=terminal};assert len(prefix)==4572
counters={'prefix':collections.Counter(),'tail':collections.Counter()}; examples={};groups={}; diffs=[]; total_ticks=0
for k in sorted(new.keys() & historic.keys()):
 n,o=new[k],historic[k];scope='prefix' if k in prefix else 'tail';g=groups.setdefault(k[0]+'/'+k[1],collections.Counter());g['runs']+=1;g['visited_whole']+=n['visited_whole'];g['original_bank_whole']+=n['original_bank_whole'];g['new_map_suffix']+=n['new_map_suffix'] is not None;g['censored']+=n['censored'];g['context_without_bank']+=n['context_without_bank'];g['omission_obstruction']+=n['omission_obstruction'];g['visited_only']+=n['visited_only'];total_ticks+=n['length']
 values={
  'first_arrow_failure':(n['first_arrow_conflict']['at'] if n['first_arrow_conflict'] else n['length'],o['first_arrow_failure']),
  'first_bank_failure':(n['first_bank_failure'] if n['first_bank_failure'] is not None else n['length'],o['first_bank_failure']),
  'original_bank_whole':(n['original_bank_whole'],o['original_map_bank_survives']),
  'new_map_suffix':(n['new_map_suffix'],o['new_map_bank_suffix']),
  'context_without_bank':(n['context_without_bank'],o['context_without_bank']),
  'omission_obstruction':(n['omission_obstruction'],o['omission_obstruction']),
  'visited_only':(n['visited_only'],o['visited_only'])}
 delta={name:[a,b] for name,(a,b) in values.items() if a!=b}
 for name,oldfield in [('bank','fixedBank'),('raw','fixedRaw'),('omission','fixedOmit'),('context','context')]:
  ix=[i for i,(a,b) in enumerate(zip(n['ticks'],o['checks'])) if a[name]!=b[oldfield]]
  if ix:delta['tick_'+name]=[{'tick':i,'new':n['ticks'][i][name],'historical':o['checks'][i][oldfield]} for i in ix]
 if delta:
  counters[scope]['runs_with_differences']+=1
  for f in delta:counters[scope][f]+=1
  diffs.append({'identity':k,'scope':scope,'differences':delta})
 for f,flag in [('preserving',n['original_bank_whole']),('breaking',not n['original_bank_whole']),('visited_only',n['visited_only']),('omission',n['omission_obstruction'])]:
  if flag and k[0]+'/'+k[1]+'/'+f not in examples:examples[k[0]+'/'+k[1]+'/'+f]={'identity':k,'summary':{x:n[x] for x in ['first_arrow_conflict','first_bank_failure','original_bank_whole','new_map_suffix','context_without_bank','omission_obstruction','visited_only']}}
for name,p in [('all_packet_state',old/'ALL_PACKET_BANK_AUDIT.json'),('all_packet_physical',old/'ALL_PACKET_PHYSICAL.json')]:
 x=json.loads(p.read_text()); ids={(a['id'],a['language'],a['stage'],a['trial']) for a in x['receipts']};assert ids=={tuple([q.split('/')[0],q.split('/')[1],q.split('/')[2],int(q.split('/')[3])]) for q in packets};assert x['packets']==224 and x['characters']==230048
 if name=='all_packet_physical':
  ours=json.loads((D/'PHYSICAL_PARTIAL.json').read_text())['records']; reference={(r['id'],r['language'],r['trial']):r for r in x['receipts']}
  for r in ours:
   q=reference[(r['id'],r['language'],r['trial'])];assert all(r[f]==q[f] for f in ('characters','key_hash','source_hash'))
out=D/'generated/differences.jsonl';out.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in diffs))
result={'status':'DISCREPANCIES_PRESERVED_NO_RESEAL','new_seal':seal['sha256'],'historical_predictions_sha256':digest(source),'identity_counts':{'new':len(new),'old':len(historic),'common':len(new.keys()&historic.keys()),'new_only':len(new.keys()-historic.keys()),'old_only':len(historic.keys()-new.keys()),'prefix':len(prefix),'tail':len(historic)-len(prefix)},'paired_bank_ticks':total_ticks,'differences_by_scope':{k:dict(v) for k,v in counters.items()},'groups':{k:dict(v) for k,v in groups.items()},'witnesses':examples,'differences_file':{'path':str(out),'sha256':digest(out),'rows':len(diffs)},'packet_audit':'224 identities and 230048 characters match each historical physical and state audit; per-state records not present there', 'caveat':'new map pairs raw bank positions at origin, not historical cyclic label translation; discrepancy not corrected or resealed'}
(D/'COMPARISON.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['identity_counts','paired_bank_ticks','differences_by_scope','groups']},indent=2))

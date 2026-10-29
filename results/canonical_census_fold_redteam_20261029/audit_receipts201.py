"""Post-stop read-only receipt comparison; does not alter the frozen census."""
import json,hashlib,collections,datetime
from pathlib import Path
R=Path(__file__).parent;P=Path('/Users/vycdev/code/NoitaEyePuzzle');S=P/'results/canonical_saved_card_census_20261029';G=R/'generated'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
manifest=json.loads((S/'GENERATED_MANIFEST.json').read_text())['files'];selected=[x for x in manifest if ('detector_output.jsonl' in x['path'] or 'detector_input.jsonl' in x['path'] or 'prepared_score_summary_' in x['path'] or x['path'].endswith(('ROW_INVENTORY.json','REUSE_GROUPS.json','RESCORED.jsonl')))]
errors=[];missing=[];verified=[]
for x in selected:
 p=P/x['path']
 if not p.is_file():missing.append(x['path']);continue
 if p.stat().st_size!=x['bytes'] or sha(p)!=x['sha256']:errors.append('manifest pin '+x['path'])
 else:verified.append(x['path'])
if missing or errors:raise RuntimeError(json.dumps({'missing':missing,'errors':errors}))
ours={x['uid']:x for x in map(json.loads,(G/'ROWS.jsonl').open())}; originals={}
def makeuid(source,phase,q):return '|'.join([source,'fresh' if phase=='main' else phase,q['id'],'none' if q.get('control') is None else 'shuffle' if q['control'] else 'original',str(q['trial'])])
for x in json.loads((R/'ALLOWLIST.json').read_text()):
 path=Path(x['path'])
 if not str(path).endswith('packets.jsonl'):continue
 source=path.parents[1].name.removesuffix('_20261029');phase=path.name.split('_')[0]
 for line in path.open():
  q=json.loads(line);u=makeuid(source,phase,q)
  if u in originals:errors.append('duplicate input '+u)
  originals[u]={'S':q['S'],'H':q['H']}
if set(originals)!=set(ours):errors.append('original row identities mismatch')
def lcp(a,b):return next((i for i,(v,w) in enumerate(zip(a,b)) if v!=w),min(len(a),len(b)))
detector_counts={}
for stage in ['census','preparation','timing32','additional32']:
 inputs=S/'generated'/f'{stage}_detector_input.jsonl';outputs=S/'generated'/f'{stage}_detector_output.jsonl'
 rows={x['uid']:x for x in map(json.loads,outputs.open())};n=0
 for line in inputs.open():
  x=json.loads(line);u=x['uid'];q=originals.get(u);y=rows.get(u);n+=1
  if not q or not y:errors.append(stage+'/missing/'+u);continue
  cuts=[max([0]+[lcp(x['S'][i],a) for a in x['S'][:i]]) for i in range(len(x['S']))]
  if x['S']!=q['S'] or y['H']!=q['H'] or y['cuts']!=cuts:errors.append(stage+'/packet_or_detector/'+u)
 if n!=len(rows):errors.append(stage+'/count')
 detector_counts[stage]=n
inventory=json.loads((S/'generated/ROW_INVENTORY.json').read_text());rowschecked=0
for x in inventory:
 q=ours.get(x['uid']);rowschecked+=1
 if not q:errors.append('inventory missing '+x['uid']);continue
 expected={'cohort':q['cohort'],'trial':q['trial'],'language':q['language'],'book':q['book']['id'],'key_semantic_sha256':q['semantic_key_sha256'],'plaintext_sha256':q['plaintext_sha256'],'producer_key_hash':q['key_hash'],'producer_source_hash':q['source_hash'],'stage':q['cohort'].split('|')[1]}
 for k,v in expected.items():
  if x.get(k)!=v:errors.append('inventory/'+k+'/'+x['uid'])
# Compare membership of reuse groups directly, not just summary totals.
reuse=collections.defaultdict(list)
for uid,q in ours.items():
 for typ,value in [('key',q['semantic_key_sha256']),('plaintext',q['plaintext_sha256']),('baseline',q['baseline_source_hash'])]:
  if value:reuse[(typ,value)].append(uid)
expected={(typ,h):set(ids) for (typ,h),ids in reuse.items() if len(ids)>1}
source={(x['kind'],x['hash']):set(x['ids']) for x in json.loads((S/'generated/REUSE_GROUPS.json').read_text())}
if expected!=source:
 for k in expected.keys()|source.keys():
  if expected.get(k)!=source.get(k):errors.append('reuse/'+str(k))
# Step172 preparation summaries are a distinct comparison export; compare directly
# against its sealed cohort table, retaining all data and status fields.
cohorts={x['cohort']:x for x in json.loads((S/'COHORTS.json').read_text())};pre={}
for x in selected:
 if 'prepared_score_summary_' in x['path']:
  obj=json.loads((P/x['path']).read_text());pre[obj['cohort']]=obj
if set(pre)!=set(cohorts):errors.append('prepared summary cohort identities')
else:
 for k,x in pre.items():
  if x!=cohorts[k]:errors.append('prepared summary differs from final/'+k)
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if not errors and not missing else 'DISCREPANCY' if errors else 'INCOMPLETE','reference_files_authenticated':len(verified),'detector_inputs_outputs':detector_counts,'inventory_rows':rowschecked,'reuse_groups':len(source),'prepared_summaries':len(pre),'errors':errors[:100],'missing':missing,'scope':'Read-only comparison of previously sealed synthetic receipts; prior post-seal rank discrepancy and stop remain unchanged.'}
(R/'RECEIPT_COMPARISON_201.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

import subprocess,json,hashlib,re,datetime
from pathlib import Path
R=Path('results/canonical_census_fold_redteam_20261029')
inv=json.loads(Path('results/canonical_saved_card_census_20261029/START_AND_FOLD_INVENTORY.json').read_text())['pending_at_start']
def blob(rev,path): return subprocess.check_output(['git','show',rev+':'+path])
base='2cc7cc0e^'; target='2cc7cc0e'; ideas=blob(target,'notes/IDEAS.md').decode(); previous=blob(base,'notes/IDEAS.md').decode()
result=[]
for item in inv:
 raw=blob(base,item['path']); after=blob(target,item['path']); digest=hashlib.sha256(raw).hexdigest(); marker=f'<!-- step172-fold sha256:{digest} step:{item["step"]} -->'
 block=ideas.split(marker,1)[1].split('<!-- /step172-fold -->',1)[0] if marker in ideas else ''
 norm=lambda s:re.sub(r'\]\((?:\.\./)+','](',s)
 lines=[x for x in raw.decode().splitlines() if x.startswith('|') and not re.match(r'^\|[\s:-]+\|',x)]
 rows=[x for x in lines if not re.search(r'\b(Tier1 ID|Idea and falsifiable|Tier 1 hypothesis|Hypothesis /|ID \||Tier1 row|Date /| Idea \||Tier \|)',x,re.I)]
 found=[norm(x) in norm(block) for x in rows]
 result.append({'step':item['step'],'path':item['path'],'expected_sha256':item['sha256'],'actual_sha256':digest,'size_matches':len(raw)==item['size'],'pin_matches':digest==item['sha256'],'original_unchanged':raw==after,'marker_count':ideas.count(marker),'candidate_rows':len(rows),'rows_found':sum(found),'missing_rows':[row for row,ok in zip(rows,found) if not ok]})
# Simulate a repeated marker-based application in memory.
replayed=ideas
for x in result:
 marker=f'<!-- step172-fold sha256:{x["actual_sha256"]} step:{x["step"]} -->'
 if marker not in replayed: replayed+='\n'+marker+'\n'
res={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':target,'parent':base,'handoffs':len(result),'items':result,'idempotent_marker_simulation':replayed==ideas,'prior_ledger_preserved_suffix':ideas.endswith(previous),'added_markers':len(re.findall(r'<!-- step172-fold sha256:',ideas))-len(re.findall(r'<!-- step172-fold sha256:',previous)),'status':'PARTIAL: candidate row extraction requires manual review; earlier fold receipts and cumulative counts unverified'}
(R/'FOLD_PARTIAL.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps({k:v for k,v in res.items() if k!='items'},indent=2)); print([(x['step'],x['candidate_rows'],x['rows_found']) for x in result])

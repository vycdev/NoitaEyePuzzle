"""Count historical handoff rows within the expressly permitted pinned IDEAS blobs."""
import subprocess,re,json,datetime
from pathlib import Path
R=Path(__file__).parent
def git(rev,path):return subprocess.check_output(['git','show',rev+':'+path]).decode()
s=git('2cc7cc0e^','notes/IDEAS.md')
def section(marker):
 block=s[s.index(marker):]; boundary=re.search(r'\n## ',block[1:]);return block[:boundary.start()+1] if boundary else block
def parse(marker):
 text=section(marker);heads=list(re.finditer(r'^### (.+)$',text,re.M));result=[]
 def sep(x):return bool(re.fullmatch(r'\|[\s:|\-]+\|\s*',x))
 for i,h in enumerate(heads):
  lines=text[h.end():heads[i+1].start() if i+1<len(heads) else len(text)].splitlines();rows=[]
  for j,line in enumerate(lines):
   if line.startswith('|') and not sep(line) and not (j+1<len(lines) and sep(lines[j+1])):rows.append(line)
   elif re.match(r'^Tier\s*1\s*\|',line,re.I):rows.append(line)
  result.append({'handoff':h.group(1),'rows':len(rows),'standalone_tier_row':sum(bool(re.match(r'^Tier\s*1\s*\|',v,re.I)) for v in rows)})
 return {'handoffs':len(result),'rows':sum(x['rows'] for x in result),'detail':result}
a=parse('## Lane handoffs folded during step122');b=parse('## Lane handoffs folded during step158');new=json.loads((R/'FOLD_PARTIAL.json').read_text());receipt=json.loads(Path('results/canonical_saved_card_census_20261029/LEDGER_FOLD.json').read_text());c={'handoffs':len(new['items']),'rows':new['row_total']};total={'handoffs':a['handoffs']+b['handoffs']+c['handoffs'],'rows':a['rows']+b['rows']+c['rows']};checks=total=={'handoffs':62,'rows':170} and c=={'handoffs':11,'rows':40} and all(x['rows_found']==x['candidate_rows'] and x['pin_matches'] and x['original_unchanged'] and x['marker_count']==1 for x in new['items']) and new['idempotent_marker_simulation'] and new['prior_ledger_preserved_suffix'] and receipt['cumulative_handoffs']==total['handoffs'] and receipt['cumulative_rows']==total['rows']
res={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if checks else 'DISCREPANCY','step122':a,'step158':b,'step172':c,'cumulative':total,'method':'Count headings and table data rows within the two explicit prior fold sections of pinned IDEAS; include step154 standalone Tier 1 pipe row. Count step172 rows against eleven pinned pending sources.','scope':'The earlier original handoff files and receipts remain outside the read contract; the check verifies represented historical row and handoff counts in the pinned ledger, not their original provenance.'}
(R/'FOLD_LEDGER_RECOUNT_201.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({k:v for k,v in res.items() if k not in ('step122','step158')},indent=2));print('step122',a['handoffs'],a['rows'],'step158',b['handoffs'],b['rows'])

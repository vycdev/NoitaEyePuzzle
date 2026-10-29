#!/usr/bin/env python3
"""Schema reconciliation of already-sealed summaries; no scoring or resampling."""
import datetime,json
from engine import ROOT,FIELDS,STRUCT
from historical_compare import BASE,normalize_cohort

def name(x):
 if x=='O3':return '124_O3'
 return normalize_cohort(x)
oldfull=json.loads((BASE/'FULL_COHORT.json').read_text());newfull=json.loads((ROOT/'generated/full_cohort.json').read_text());full={}
for oldname,prior in oldfull.items():
 c=name(oldname);n=newfull[c];pairs={k:[n[k],prior[k]] for k in ('v3','v5','literal_v3','literal_v5')};mapping={'early':'F_early','late':'F_late'}
 flags={k:[n['endpoints'][k]['contains'],prior['flags'][mapping.get(k,k)]] for k in FIELDS}
 flags.update({k:[n['structure_flags'][k],prior['flags'][k]] for k in STRUCT});flags['zero_doubles']=[n['doubles']==0,prior['flags']['zero_doubles']]
 full[c]={'decisions':pairs,'flags':flags,'all_equal':all(a==b for a,b in list(pairs.values())+list(flags.values()))}
validation=json.loads((ROOT/'VALIDATION_SEAL.json').read_text())['cells'];oldt=json.loads((BASE/'TABLES.json').read_text());table={}
for old in oldt:
 c=name(old['cohort']);key=old['mode']+'|'+c;new=validation[key];mapping={'early':'F_early','late':'F_late'}
 differences={}
 for field,newkey,oldkey in [('v3_pass','v3','v3_pass'),('v5_pass','v5','v5_pass')]:
  differences[field]=[new.get(newkey,0),old[oldkey]]
 failures={k:[new.get('fail_'+k,0),old['component_failures'].get(mapping.get(k,k),0)] for k in FIELDS+STRUCT+['zero_doubles']}
 onset={str(k):[new.get('onset_distribution_'+str(k),0),old['onset_distribution'].get(str(k),0)] for k in sorted(set(int(x.split('_')[-1]) for x in new if x.startswith('onset_distribution_'))|set(map(int,old['onset_distribution'])))}
 table[key]={'pass_counts':differences,'component_failures':failures,'onset_distribution':onset,'identical_component_counts':all(a==b for a,b in failures.values()),'identical_onset_distribution':all(a==b for a,b in onset.values())}
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'full_cohort':full,'all_full_cohort_equal':all(x['all_equal'] for x in full.values()),'tables':table,'scope':'Schema mapping applied after seal to existing outputs only; no replacement RNG, recomputation or tuning.'}
(ROOT/'SEMANTIC_SUMMARY_COMPARISON.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'all_full_cohort_equal':r['all_full_cohort_equal'],'tables':len(table),'identical_component_cells':sum(x['identical_component_counts'] for x in table.values()),'identical_onset_cells':sum(x['identical_onset_distribution'] for x in table.values())}))

"""Post-census metadata-only supplement for two missing book strata."""
import census666 as c
import json,time

def main():
 c.stamp('supplement_before');t=time.monotonic();jobs,ids=c.allocation();meta=c.loadmeta();freeze=json.loads((c.D/'VALIDATION_FREEZE.json').read_text());prior=set(freeze['all_validation_trials']); chosen=[]
 for lang,book in [('fi',45046),('fi',7000),('en',1400),('en',1342)]:
  trial=min(r['trial'] for r in meta.values() if r['id']=='R_6_3' and r['language']==lang and r['book']['id']==book and r['trial'] not in prior and r['trial'] not in chosen)
  chosen.append(trial)
 c.write(c.D/'SUPPLEMENT_FREEZE.json',{'trial_ids':chosen,'selection':'post-census, deterministic from identity/language/book metadata only; two missing Finnish books plus two English blocks for balance','prior_preselected_blocks':16})
 ps=c.read_selected(set(chosen));n=c.verify_selected(ps,ids,chosen,meta)
 c.write(c.D/'SUPPLEMENT.json',{'status':'PASS','trials':chosen,'packets':n,'physical_originals':sum(not p['control'] for p in ps),'nulls':sum(p['control'] for p in ps),'seconds':time.monotonic()-t,'qualification':'post-census supplement; does not retroactively make original 16 cover all nine books'})
 c.stamp('supplement_checkpoint')
if __name__=='__main__':main()

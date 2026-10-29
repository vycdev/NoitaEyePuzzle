"""Finish preparation through the exact final receipt path, before freeze."""
from common import *
import receipts,stats,onset,shape,recount,math

def main():
 clock('Stage1 before final-receipt rehearsal',True);qs=rows(GEN/'rehearsal_packets.jsonl');ss=rows(GEN/'rehearsal_scores.jsonl');ids=list(dict.fromkeys(q['trial'] for q in qs));receipt=receipts.bundle(qs,ss,ids);(GEN/'rehearsal_final_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');(GEN/'rehearsal_final_manifest.json').write_text(json.dumps(dict(files=[pin(GEN/'rehearsal_final_receipt.json')]),indent=2)+'\n')
 scores=rows(OLD/'generated/pilot_scores.jsonl');region=json.loads((OLD/'V5_REGION.json').read_text());checks=[];maxerr=0.
 for q in rows(GEN/'saved_replay_packets.jsonl'):
  s=next(s for s in scores if s['id']==q['id'] and s['trial']==q['trial'] and not s['control']);o=onset.recount(q['S']);op=[sum(o['opportunities'][a:b]) for a,b in EDGES];d=stats.index_simple(o['bins'],op)
  for new,oldname in [('rate_ratio_early','F_early'),('rate_ratio_late','F_late'),('index_log_rate_slope','log_rate_slope'),('early_over_flat_ratio','R_early_over_R_flat')]:
   assert abs(d[new]-s[oldname])<=1e-9;maxerr=max(maxerr,abs(d[new]-s[oldname]))
  hist=all(s[k] is not None and r['central95'][0]<=s[k]<=r['central95'][1] for k,r in region['ranges'].items());assert hist==s['v5'];rr=recount.runs(q['S']);assert rr['whole_overlap_longest']==s['longest_postfork_run'] and rr['whole_overlap_pairs_ge8']==s['pairs_run_ge8']
  checks.append(dict(id=q['id'],trial=q['trial'],extra_saved_scalar_run_selector_fields_exact=True))
 save('PREPARATION_EXTRA.json',dict(status='PASS',final_receipt_path_rehearsed=True,final_independent16=receipt['independent_final_records'],historical_all_additional_score_fields=checks,maximum_error=maxerr,historical_box_qualification='Read solely to replay historical boolean selector fields; never used as an adopted packet-v5 box or new screen gate.',preparation_repairs='No scientific mismatch found; shell PATH and nice limitations already documented.'))
 clock('Stage1 final-receipt rehearsal checkpoint')
if __name__=='__main__':main()

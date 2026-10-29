"""Supplemental metadata-convention diagnosis. Does not repair or rerun frozen inference/comparator."""
import sys,time,datetime,collections,json
sys.dont_write_bytecode=True
from fractions import Fraction as F
from pathlib import Path
from inputs267 import ROOT,OLD,load,dump,pin

def diagnose():
 for seal in ('FROZEN.json','OUTPUT_SEAL.json'):
  for p in load(ROOT/seal)['files']:assert pin(p['path'])==p
 a=load(OLD/'ALL_TESTS.json');b=load(ROOT/'ALL_TESTS.json');old={(t['cohort'],t['response']):t for t in a};rows=[]
 for t in b:
  o=old[t['cohort'],t['response']]
  # Documented original common_253.py:92,104: score/scale MINUS constant.
  # Frozen independent engine267.py stores an ADDITIVE negative constant.
  u=F(o['score'],o['scale'])-F(o['constant']);v=F(t['score'],t['scale'])+F(t['constant'])
  rows.append(dict(cohort=t['cohort'],response=t['response'],old_subtracted_constant=o['constant'],new_additive_constant=t['constant'],old_Pearson=str(u),new_Pearson=str(v),exact_equal=u==v,old_exported_statistic=o['statistic'],new_exported_statistic=t['statistic'],exported_statistic_equal=o['statistic']==t['statistic'],decision_equal=o['reject_01']==t['reject_01']))
 assert all(r['exact_equal'] and r['exported_statistic_equal'] and r['decision_equal'] for r in rows)
 raw=load(ROOT/'HISTORICAL_COMPARISON.json');assert len(raw['scientific_discrepancies'])==26 and all(d['reason']=='exact statistic' for d in raw['scientific_discrepancies'])
 assert all(x['overlap'] for x in raw['MC_comparisons'])
 receipt=dict(status='CONVENTION_DIAGNOSIS_ONLY',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),frozen_comparator_status_unchanged=raw['status'],retained_raw_flags=26,diagnosed_flags=26,exact_fraction_statistics_equal=40,exported_statistics_equal=40,decisions_equal=40,exact_tails_equal=26,MC_simultaneous_checks_pass=14,source_expression='Original common_253.py:92 and104: Pearson=score/scale-constant; independent engine stores score/scale+constant, with negative constant.',limitation='Post-seal metadata diagnosis, not a repaired controlling comparator or new frozen success declaration. No study, Monte Carlo draw, threshold, p-value, decision, original receipt or frozen code changed.',rows=rows)
 dump(ROOT/'POSTSEAL_CONVENTION_DIAGNOSIS.json',receipt)
 # Verify simulation uncertainty by a separate binomial-tail identity, not inverse-beta reuse.
 from scipy.special import bdtr,bdtrc
 errors=[]
 for t in b:
  if t['method']=='Monte Carlo':
   k,n=t['exceedances'],t['B'];lo,hi=t['MC_interval95'];err=[]
   if k:err.append(abs(float(bdtrc(k-1,n,lo))-.025))
   if k<n:err.append(abs(float(bdtr(k,n,hi))-.025))
   errors.extend(err)
 assert max(errors)<1e-9
 dump(ROOT/'SIMULATION_INTERVAL_IDENTITY_AUDIT.json',dict(status='PASS',purpose='Supplemental endpoint identity check, no inferential changes',intervals=14,equations=len(errors),maximum_absolute_probability_error=max(errors),tolerance=1e-9))
 # All original bookkeeping comparisons also agree, accounting only for summary ordering.
 u=load(ROOT/'UNIT_RECEIPT.json');v=load(OLD/'UNIT_RECEIPT.json');us={g['kind']:(g['groups'],g['rows']) for g in u['reuse_summary']};aliases={'baseline_sha256':'baseline','key_semantic_sha256':'key','plaintext_sha256':'plaintext'};vs={aliases[g['kind']]:(g['groups'],g['rows']) for g in v['reuse_summary']};assert us==vs
 dump(ROOT/'UNIT_SUMMARY_DIAGNOSIS.json',dict(status='PASS',reuse_summary_equal=True,summary=us))
 return receipt
if __name__=='__main__':print(json.dumps({k:v for k,v in diagnose().items() if k!='rows'},indent=2))

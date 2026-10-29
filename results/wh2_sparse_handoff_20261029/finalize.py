"""Delivery only: no experimental draws or scientific repairs."""
from common import *
import csv,receipts,run

def main():
 run.verify();clock('Stage5 before compact delivery receipts');available=[s for s in ['pilot','screen','confirm'] if (GEN/(s+'_scores.jsonl')).exists()];all_scores=[]
 for stage in available:
  for s in rows(GEN/(stage+'_scores.jsonl')):all_scores.append(dict(stage=stage,**s))
 fields=['stage','trial','id','language','book','S2','E8','C6','D66','flatness','b','bc','T_b','T_bc','EW_b','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','corner','triple','onset_corner','guards','handoffs','restoration_swaps']
 extra=['155_'+k for k in __import__('stats').NAMES155]+['run_'+k for k in __import__('stats').runs_dummy()]
 with (OUT/'CASES.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields+extra);w.writeheader()
  for s in all_scores:w.writerow({**{k:s[k] for k in fields},**{'155_'+k:v for k,v in s['marginals155'].items()},**{'run_'+k:v for k,v in s['runs164'].items()}})
 clocks=rows(OUT/'CLOCK.jsonl');p=read('PILOT.json');s=read('SCREEN.json');c=read('CONFIRM.json')
 save('FINAL.json',dict(status='COMPLETE',binding_decision=p['decision'] if not p['advance'] else s['decision'] if not s['advance'] else c['decision'],pilot='COMPLETE',screen=s['status'],confirmation=c['status'],final_stage=available[-1],fresh_trial_groups=len(all_scores)//3,fresh_packets=len(all_scores),synthetic_roundtrip_characters=1027*len(all_scores),validation=read('VALIDATION.json')['status'],readable_Eye_text=False,Eye_reads=0,no_recovery_or_SIGNAL=True,scientific_finish_utc=clocks[-1]['utc'],charged_seconds=clocks[-1]['charged_seconds'],formal_precheck=read('PRECHECK.json')['status'],protocol_sha256=(OUT/'protocol.sha256').read_text().strip(),limitations=['Finite frozen-source-prior pilot; failure is not a family exclusion.','No main or confirmation sampling after any binding gate failure; NOT_RUN is not zero hits.','Pooled occupancy is not triangle power or first-return hazard.','No packet-v5 box adopted; 155 marginal and 171 diagnostic conventions are separate.','Supplied synthetic plaintext roundtrips are mechanical controls, not a recovered Eye reading.']))
 clock('Stage5 compact delivery receipts checkpoint');save('GENERATED_MANIFEST.json',receipts.manifest(GEN));run.verify()
if __name__=='__main__':main()

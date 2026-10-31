from common750 import *
def main():
 out={}
 for stage,name in (('screen','SCREEN_TABLES'),('pilot','PILOT_TABLES'),('main','MAIN_TABLES'),('frame_report','FRAME_REPORT_TABLES')):
  if not (G/stage/'rows.jsonl').exists():continue
  rr=[{k:r[k] for k in ('trial','id','machine','language','control','S2','CM','overshoot_T','R','J','M')} for r in stream(G/stage/'rows.jsonl')];by=collections.defaultdict(list)
  for r in rr:by[r['id']].append(r)
  z={}
  for arm,v in by.items():
   cm=[r for r in v if r['CM']];z[arm]=dict(n=len(v),CM=len(cm),CM_overshoot_T=sum(r['overshoot_T'] for r in cm),CM_overshoot_R=sum(r['R']>363 for r in cm),CM_overshoot_J=sum(r['J']>111 for r in cm),CM_overshoot_M=sum(r['M']>252 for r in cm),overshoot_any_all_blocks=sum(r['overshoot_T'] for r in v))
  tab=load(P/(name+'.json'));cells={k:{c:v.get(c,dict(n=0,K0_only_CM=0,context_only_CM=0,both_CM=0)) for c in ('00','01','10','11')} for k,v in tab['common_block_S2_band_2x2'].items()}
  p=G/stage/'table_ledger.json';ledger=load(p);source_seal=dict(ledger_sha256=sha(p),repair_object_hash=objsha(ledger['repairs']))
  save('table_ledger_seal.json',source_seal,G/stage)
  details={}
  for lang in ('all','en','fi'):
   groups={a:[r for r in v if lang=='all' or r['language']==lang] for a,v in by.items()}
   for arm,v in groups.items():
    if not v or v[0]['control']:continue
    own=groups.get(arm+'_NULL',[]);baseline=groups.get('K0',[])
    details[arm+'/'+lang]=dict(vs_own_null=paired(v,own) if own else None,vs_K0=paired(v,baseline) if baseline and arm!='K0' else None)
  out[stage]=dict(arms=z,paired_exact_details=details,common_block_S2_band_2x2=cells,table_control_ledger=pin(p),table_control_seal=source_seal)
 save('CM_OVERSHOOT_AND_BAND_CELLS.json',dict(status='LATE_DESCRIPTIVE',stages=out,zero_cells_explicit=True,labels_unaffected=True))
if __name__=='__main__':main()

from common750 import *
p=P/'final_descriptive750.py';s=p.read_text();needle="out[stage]=dict(arms=z,common_block_S2_band_2x2=cells,table_control_ledger=pin(p),table_control_seal=source_seal)";replacement="""details={}
  for lang in ('all','en','fi'):
   groups={a:[r for r in v if lang=='all' or r['language']==lang] for a,v in by.items()}
   for arm,v in groups.items():
    if not v or v[0]['control']:continue
    own=groups.get(arm+'_NULL',[]);baseline=groups.get('K0',[])
    details[arm+'/'+lang]=dict(vs_own_null=paired(v,own) if own else None,vs_K0=paired(v,baseline) if baseline and arm!='K0' else None)
  out[stage]=dict(arms=z,paired_exact_details=details,common_block_S2_band_2x2=cells,table_control_ledger=pin(p),table_control_seal=source_seal)"""
assert needle in s;p.write_text(s.replace(needle,replacement))

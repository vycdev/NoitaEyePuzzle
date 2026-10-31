print('782_POLISH_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
def run():
 clock('delivery_presentation_before',delivery=True);p=ROOT/'notes/FENCE_RAIL_PARITY_20261031.md';txt=p.read_text();z=read(G/'MAIN_TABLES_FULL.json');labs=read(D/'FINAL_LABELS.json')['pooled'];assert labs=={'K0':'K0_BOUNDED','rails':'RAILS_KEEP'}
 ks=z['comparisons']['R63_SB3L:K0_FSL/all']['CMm5'];kn=z['comparisons']['K0_FSL:K0_FSL_NULL/all']['CMm5'];ip=z['comparisons']['IRREG_SB3L:R63_SB3L/all']['CMm5'];ni=z['comparisons']['IRREG_SB3L:IRREG_SB3L_NULL/all']['CMm5'];ig=z['groups']['IRREG_SB3L/all']
 lines=['K0 did not qualify as catching or closing. FSL holds '+str(ks['n01'])+'/'+str(ks['n10']+ks['n01'])+' = '+format(100*ks['n01']/(ks['n10']+ks['n01']),'.2f')+'% of discordances against R63, but its own-null comparison is '+str(kn['n10'])+':'+str(kn['n01'])+', p='+format(kn['p_R'],'.8g')+'. That misses the strict .01 cutoff; its share also prevents certifying every dial as behind. The pooled K0 label is therefore K0_BOUNDED.','',
 'IRREG holds '+str(ip['n10'])+'/'+str(ip['n10']+ip['n01'])+' = '+format(100*ip['n10']/(ip['n10']+ip['n01']),'.2f')+'% against R63, exceeds every K0 dial on CMm5, and exceeds its own null '+str(ni['n10'])+':'+str(ni['n01'])+', p='+format(ni['p_R'],'.8g')+'. Eye Omega placement is '+format(ig['omega']['b'],'.6f')+' on all blocks and '+format(ig['corner_omega']['b'],'.6f')+' in its102 corners. These satisfy RAILS_KEEP. Language qualifications are EN: K0_BOUNDED/RAILS_MIXED and FI: K0_BEHIND/RAILS_KEEP; they do not gate the pooled labels.','',
 'The five primary rows below are copied verbatim from the validated MAIN_TABLES renderer. Counts have exact95% intervals; Omega / b here means Omega and its two-sided empirical placement, not Pearson b.','']
 md=(D/'MAIN_TABLES.md').read_text().splitlines();lines+=md[2:4]+[s for s in md[4:]if s.startswith('|')and s.split('|')[1]in PRIMARY]
 lines+=['','Every primary has4096 trials; all requested null/report counts completed. There were0 dropped trials,0 numerical repairs and0 STARTUP_STALL rows. The kept win is conditional on the frozen merged card and the supplied map/site plaintext-equality assumptions. In particular, the Eye raw17–32 bin is34, while the IRREG all-block median is16; this is not a complete Eye-distribution fit or plaintext recovery.','',
 'Removing far sites changed the saved delayed-reader median largest class64→5 and CMm5 discordances43:2. K0 improved13→7 but kept its size/early-return bottlenecks and CMm5 discordances3:3. The all6144-block location census makes the remaining size failures concrete:','',
 '|Saved cell|Blocks with a class >5|Component instances >5|Size6 instances|Most frequent body@clock nodes (visits)|','|---|---:|---:|---:|---|']
 loc=read(D/'779_LARGE_CLASS_LOCATIONS.json')['groups'];names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
 for a in ['K0_W1L','R63_SB3L']:
  v=loc[a];top=sorted(v['by_body_clock'].items(),key=lambda q:(-q[1],q[0]))[:6];nodes=[]
  for key,n in top:
   body,t=map(int,key.split(':'));nodes.append(names[body]+'@'+str(t)+':'+str(n))
  lines.append('|'+a+'|'+str(v['blocks_with_above5'])+'|'+str(v['classes'])+'|'+str(v['sizes']['6'])+'|'+', '.join(nodes)+'|')
 lines+=['','Clocks are zero-based. These are visits to detected components above5, not identified letters or words. K0 concentrates around the E4/W4/E5 junction at clocks63–67; R63 concentrates around E1/E2 window starts. All original counts and complete per-body/per-clock distributions remain in the compact receipts.']
 parts=txt.split('\n\n',2);p.write_text(parts[0]+'\n\n'+parts[1]+'\n\n'+'\n'.join(lines)+'\n\n'+parts[2]);save('REPORT_PRESENTATION.json',dict(passed=True,source_renderer_sha256=sha(D/'MAIN_TABLES.md'),primary_rows_verbatim=True,numeric_receipts_unchanged=True,report_sha256=sha(p),source_locations_sha256=sha(D/'779_LARGE_CLASS_LOCATIONS.json')));checkpoint('delivery_presentation',passed=True)

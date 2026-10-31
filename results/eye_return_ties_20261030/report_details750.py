from common750 import *
p=P/'report750.py';s=p.read_text();needle="  lines+=['','Optional FRAME_PRODUCT main status:"
idx=s.index(needle)
block="""  cmover=load(P/'CM_OVERSHOOT_AND_BAND_CELLS.json')['stages']['main']['arms']
  lines+=['','|Main arm|CM blocks|CM overshoot any / R / J / M above T|','|---|---:|---|']
  for m in MAIN:
   d=cmover[m];lines.append('|'+m+'|'+str(d['CM'])+'|'+'/'.join(str(d[k]) for k in ('CM_overshoot_T','CM_overshoot_R','CM_overshoot_J','CM_overshoot_M'))+'|')
  lines+=['','|Main arm|Five floor hit rates [exact95% each]|','|---|---|']
  for m in MAIN:
   d=final['groups'][m+'/all'];lines.append('|'+m+'|'+'; '.join(str(d['floors'][k]['count'])+'/'+str(d['n'])+' '+ci(d['floors'][k]['exact95']) for k in FLOORS)+'|')
  lines+=['Pilot whole-rule CONTEXT_FAVOURED power is '+f(power['couplings']['independent']['CONTEXT_FAVOURED']['probability'])+' '+ci(power['couplings']['independent']['CONTEXT_FAVOURED']['exact95'])+', below the frozen80% rule. Main was completed descriptively by the pre-pilot controller, with UNPOWERED binding and no gate relaxation. In main, R_6_3 has p='+f(final['tests']['R_6_3']['vs_K0'])+' against K0 but p='+f(final['tests']['R_6_3']['vs_null'])+' against its matched512-block own-null subset. IRREG has p='+f(final['tests']['IRREG_R6_3']['vs_K0'])+' and '+f(final['tests']['IRREG_R6_3']['vs_null'])+' respectively; neither Context arm passes both p<.01 tests. Full paired counts and CM-specific overshoot are in '+link('CM_OVERSHOOT_AND_BAND_CELLS.json')+'.','']
"""
s=s[:idx]+block+s[idx:];s=s.replace('|Main arm|Five occupancy-bin counts [95% each]|CM overshoot of T|','|Main arm|Five occupancy-bin counts [95% each]|All-block overshoot of T|');p.write_text(s)
p=P/'housekeep750.py';s=p.read_text().replace('On October 30, I tested','On October 30–31, I tested');p.write_text(s)

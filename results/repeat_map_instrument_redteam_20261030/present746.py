"""Late descriptive presentation only; all verdict consumers were sealed pre-scan."""
from instrument746 import *

def main(outdir=D,source=D,record_clock=True):
 if record_clock:clock('presentation_before')
 outdir.mkdir(parents=True,exist_ok=True);cc=load(source/'CLASS_SIZE_CENSUS.json');ss=load(source/'SENSITIVITY.json');band=load(source/'BAND_VERDICT.json');tails=load(source/'EXACT_PRIMARY_TAILS.json')['tails'];cross=load(source/'NULL_BAND_CROSS_644.json')['R63'];lines=['|Cohort|Scope|Arm|n|Maximum class≤5 (exact95%)|Maximum≤5 AND J≥111 (exact95%)|Per-packet mean class size 2.5% /median /97.5%|Undefined mean|','|---|---|---|---:|---|---|---|---:|']
 def fmt(e):return str(e['count'])+'/'+str(e['n'])+' '+str(e['exact95'])+(' (upper bound)' if e['count']==0 else '')
 for c in COHORTS:
  for scope in SCOPES:
   for arm,z in cc[c][scope].items():
    v=z['marginal'];q=v['mean_class_size'];lines.append('|'+ '|'.join(map(str,[c,scope,arm,v['n'],fmt(v['max_class_le5']),fmt(v['max_class_le5_and_Jge111']),str(q['central95'][0])+' / '+str(q['median'])+' / '+str(q['central95'][1]),v['undefined_mean']]))+'|')
 (outdir/'CLASS_SIZE_TABLES.md').write_text('\n'.join(lines)+'\n\nEye:363/111=3.27027027027027; maximum5; histogram2:41,3:17,4:35,5:18. A single observation, not a rate. Full per-size medians, exact order-statistic median intervals and corner/E conditional tables: CLASS_SIZE_CENSUS.json.\n')
 lines=['|L|Eye R/J/M|Arm|R central95% /median|J central95% /median|M central95% /median|Within-corner24 J central95% /median|','|---:|---|---|---|---|---|---|']
 for minimum in ('22','23','24','25','26'):
  for arm in ('K0','R_6_3','R_8_0'):
   z=ss['marginal'][minimum][arm];h=ss['within_frozen_corner24'][minimum][arm]['J'];cells=[minimum,'/'.join(str(ss['T_L'][minimum][k]) for k in ('R','J','M')),arm]
   for k in ('R','J','M'):cells.append(str([z[k]['q025'],z[k]['q975']])+' / '+str(z[k]['median']))
   cells.append(str([h['q025'],h['q975']])+' / '+str(h['median']));lines.append('|'+ '|'.join(cells)+'|')
 (outdir/'SENSITIVITY_TABLES.md').write_text('\n'.join(lines)+'\n\n'+ss['label']+'; broken L='+str(ss['broken_L'])+'; '+str(ss['blocks_completed'])+' common blocks. Full histogram and placements in EYE_L_RECEIPT/SENSITIVITY.json.\n')
 lines=['|Scope|Definition|Original band|Null band|n|Original-only corner|Null-only corner|Both|Neither|','|---|---|---|---|---:|---:|---:|---:|---:|']
 for scope in SCOPES:
  for definition in ('group_corner','context_corner','banded_context_corner'):
   for cell in ('in,in','in,out','out,in','out,out'):
    z=cross[scope][definition][cell];a,b=cell.split(',');lines.append('|'+ '|'.join(map(str,[scope,definition,a,b,z['n'],z['wins'],z['losses'],z['both'],z['neither']]))+'|')
 (outdir/'NULL_BAND_CROSS_644.md').write_text('\n'.join(lines)+'\n\nK0 own-null: unavailable in644 archive.\n')
 lines=['|Definition|Band label|R63 vs K0 wins/losses /p|R63 vs own null both-in-band wins/losses /p|','|---|---|---|---|']
 for name,z in band['conventions'].items():
  a,b=z['vs_K0'],z['vs_own_null_in_band_common'];lines.append('|'+ '|'.join(map(str,[name,z['label'],str([a['wins'],a['losses']])+' / '+tails[name]['vs_K0']['decimal_p_45digits'],str([b['wins'],b['losses']])+' / '+tails[name]['vs_own_null_in_band_common']['decimal_p_45digits']]))+'|')
 (outdir/'BAND_TESTS.md').write_text('\n'.join(lines)+'\n')
 save('PRESENTATION_SCOPE.json',{'status':'LATE_DESCRIPTIVE','consumers':['CLASS_SIZE_TABLES.md','SENSITIVITY_TABLES.md','NULL_BAND_CROSS_644.md','BAND_TESTS.md'],'reason':'New presentation wrappers after first full scan; they read sealed numerical receipts and supply no verdict or selection input. Core table reducers/renderer were rehearsed pre-scan.','primary_rebuild':'EMPTY_REBUILD.json','readable_unknown_text':False},outdir)
 if record_clock:clock('presentation_checkpoint')
if __name__=='__main__':main()

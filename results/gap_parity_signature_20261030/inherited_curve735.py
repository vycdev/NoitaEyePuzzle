"""Report join to already committed632 arm summaries; no packet recount or new J claim."""
from common735 import *
import csv
src=ROOT/'results/action_strength_dose_v2_20261030/SELECTION_SUMMARY.json';old=load(src);tab=load(P/'CENSUS_TABLES.json');rows=[]
for k in (2,4,6,8,12,16,24,32,41):
 for d in (0,2,3):
  arm=f'R_{k}_{d}';v=tab['632_selection/'+arm+'/all/all'];s=old[arm];rows.append({'arm':arm,'k':k,'d':d,'n':v['n'],'Omega_ratio_of_means':v['raw']['ratio_of_means'],'Omega_median':v['raw']['median_Omega'],'S2_inherited_median':s['S2'],'J5_inherited_count':s['joint_count'],'C5_inherited_count':s['corner_count'],'component_J_median':None})
for k in (16,24,32,41):
 arm=f'G_{k}';v=tab['632_selection/'+arm+'/all/all'];s=old[arm];rows.append({'arm':arm,'k':k,'d':0,'n':v['n'],'Omega_ratio_of_means':v['raw']['ratio_of_means'],'Omega_median':v['raw']['median_Omega'],'S2_inherited_median':s['S2'],'J5_inherited_count':s['joint_count'],'C5_inherited_count':s['corner_count'],'component_J_median':None})
with (P/'DOSE_CURVE.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
save('DOSE_CURVE_PROVENANCE.json',{'source':pin(src),'inherited_fields':['S2 median','J5 joint_count','C5 corner_count'],'current_fields':['raw Omega median','raw Omega ratio_of_means'],'component_J':'NOT_MEASURED_BY_STAGE3_CAP: original632 summaries do not contain passage-component J. No new packet/component census is run after the40-minute cap. Fresh Stage4 component J is measured and validated separately.','rows':len(rows)})

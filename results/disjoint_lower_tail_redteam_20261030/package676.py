import json,hashlib,pathlib
from rebuild676 import *
from consumer676 import anatomy
clock('packaging_before');design=json.loads((D/'DESIGN.json').read_text());tables=json.loads((G/'independent_tables.json').read_text());boot=json.loads((G/'independent_boot.json').read_text());summary={}
for s,d in design.items():
 save(f'TABLES_{s}.json',tables[s]);save(f'CONTRASTS_{s}.json',boot['studies'][s]);rs=json.loads((G/f'rows_{s}.json').read_text());ja={a:anatomy([r for r in rs if r['id']==a and r['floors']['J5']]) for a in d['arms']};save(f'ANATOMY_JOINT_{s}.json',ja)
 summary[s]={}
 for a,z in tables[s].items():
  A=z['ALL'];J=z['J5'];summary[s][a]={'N':A['denominator'],'F_le3':A['F_le3'],'B_le47':A['B_le47'],'joint_N':J['denominator'],'joint_F_le3':J['F_le3'],'joint_B_le47':J['B_le47'],'coordinates_all':A['published_coordinates'],'intersection_all':A['posthoc_intersection'],'intersection_joint':J['posthoc_intersection'],'low_F_anatomy':z['anatomy']['low_F'],'all_anatomy':z['anatomy']['full']}
save('SUMMARY.json',summary)
p=json.loads((D/'PILOT.json').read_text());p['missing']='At pilot time the separate consumer rebuild was not run; its later match is recorded in PILOT_REPORT_POSTHOC.json.';p['status']='CHRONOLOGY_DEFECT';p['original_forecast_decision']='PASS (incorrectly treated report prerequisite as satisfied)';save('PILOT.json',p)
v=json.loads((D/'VALIDATION.json').read_text());v['status']='PASS_WITH_PILOT_CHRONOLOGY_DEFECT';v['remaining']='None for scientific arrays; pilot consumer rebuild occurred after census.';save('VALIDATION.json',v)
save('STATUS.json',{'status':'INCOMPLETE','scientific_comparison':'All checked scientific rows, tables, anatomy, strata and contrasts match 652.','reason':'Separate consumer rebuild of pilot occurred after census, contrary to required pre-census pilot chronology.','readable_unknown_text':False,'eye_input_access':False})
clock('packaging_checkpoint')

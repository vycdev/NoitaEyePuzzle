from common import *
import copy
from analysis import finalizer
from report import scientific_text,cases_csv
ss=rows(GEN/'fixture_scores.jsonl');screen_scores=[]
for a in ['TB3',*ARMS]:
 for l in ['en','fi']:screen_scores += [s for s in ss if s['id']==a and s['language']==l][:8]
z=finalizer(screen_scores,'screen')['result'];none=copy.deepcopy(z);none['advanced']=[]
p=dict(status='NOT_RUN',verdict='NONE');t=scientific_text(none,p,read('CAPABILITY.json'));assert 'NOT RUN' in t
save('generated/rehearsal/full_none_screen.json',none);(GEN/'rehearsal/full_none_report.md').write_text(t)
for arms in [['RA12'],['RA12','RP16']]:
 z2=copy.deepcopy(z);z2['advanced']=arms;p2=finalizer([s for s in ss if s['id'] in ['TB3',*arms]],'pilot',arms)['result']
 for outcome in ['NONE','CANDIDATE']:
  p3=copy.deepcopy(p2);p3['verdict']={a:outcome for a in arms};t=scientific_text(z2,p3,read('CAPABILITY.json'));assert outcome in t
  (GEN/('rehearsal/pilot_'+str(len(arms))+'_'+outcome+'.md')).write_text(t)
csv=cases_csv(screen_scores);assert len(csv.splitlines())==81;(GEN/'rehearsal/cases.csv').write_text(csv)
save('EXPORT_REHEARSAL.json',dict(status='PASS',actual_renderer=True,none=True,one_arm_pilot=True,two_arm_pilot=True,candidate=True,csv_rows=80,all_before_study_seal=not (OUT/'STUDY_SEAL.json').exists()))
clock('Stage2 exporter rehearsal checkpoint')

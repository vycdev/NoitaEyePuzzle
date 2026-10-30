import json,datetime,pathlib
from consumer696 import report,save_report
# Exactly 4096 paired blocks; 40 selected, one from book 1 and 39 from book 2.
blocks=[]
for i in range(4096):
 book=1 if i==0 else 2
 value=0 if i!=39 else 40
 blocks.append({'trial':i,'language':'en','book':book,'R_6_3':{'value':value,'corner':i<40},'K0':{'value':0,'corner':False}})
a=report(blocks,[1,2,3,4,5,6,7,8,9]);D=pathlib.Path('results/r63_english_outlier_leverage_redteam_20261030/generated/deletion_fixture');save_report(a,D)
r=json.loads((D/'tables.json').read_text())
def select(d):return next(x for x in r if x['scope']=='en' and x['arm']=='R_6_3' and x['selection']=='corner' and x['law']=='allocation' and x['deleted']==d)
before,after=select(None),select(1)
assert before['n']==40 and after['n']==39 and before['band']==[0,0] and after['band']==[0,40] and not before['inside'] and after['inside']
open('results/r63_english_outlier_leverage_redteam_20261030/DELETION_FIXTURE.json','w').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','total_originals':8192,'corner_before':40,'corner_after':39,'band_before':[0,0],'band_after':[0,40],'inside_before':False,'inside_after':True},indent=2)+'\n')
print('PASS 8192 allocation deletion fixture')

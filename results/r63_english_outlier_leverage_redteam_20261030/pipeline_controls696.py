import datetime,json,pathlib,shutil
from fractions import Fraction
from consumer696 import report,save_report,compare_report,markdown
from coordinates696 import dense
D=pathlib.Path('results/r63_english_outlier_leverage_redteam_20261030/generated/control_reports')
if D.exists():shutil.rmtree(D)
S=[list(range(83)),list(range(82,-1,-1))];cuts=(0,0)
def coord(s,h):
    a=dense(s,h,cuts);return a['C6_num']/a['C6_den']
def faulty_coord(s,h):return coord(s,h)+1

def pipeline(fn,writer=markdown):
    v=fn(S,[])
    blocks=[{'trial':0,'language':'en','book':1,'R_6_3':{'value':v,'corner':True},'K0':{'value':v,'corner':True}}]
    return report(blocks,[1]),writer
r,w=pipeline(coord);save_report(r,D/'base',w)
r,w=pipeline(faulty_coord);save_report(r,D/'reducer',w);assert not compare_report(D/'base',D/'reducer')
def faulty_renderer(rows):return markdown(rows).replace('scope','wrong',1)
r,w=pipeline(coord,faulty_renderer);save_report(r,D/'renderer',w);assert not compare_report(D/'base',D/'renderer')
assert (D/'base'/'tables.json').exists() and (D/'base'/'tables.md').exists()
print('PASS injected coordinate and renderer')
open('results/r63_english_outlier_leverage_redteam_20261030/PIPELINE_CONTROLS.json','w').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','injected_actual_reducer_and_renderer':True,'limitations':'Not the full-size pipeline; coordinate wiring to historical corpus and bootstrap is not complete.'},indent=2)+'\n')

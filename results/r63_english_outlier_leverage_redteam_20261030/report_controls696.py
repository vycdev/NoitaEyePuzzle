from fractions import Fraction
import copy,datetime,json
from consumer696 import report,weights,place,render,markdown
books=[1,2,3,4,5,6,7,8,9]
blocks=[]
for i in range(4096):
    lang='en' if i%9<3 else 'fi';book=books[i%9]
    blocks.append({'trial':i,'language':lang,'book':book,'R_6_3':{'value':30 if i%4 else 40,'corner':True},'K0':{'value':-.1 if i%4 else .1,'corner':True}})
expected=report(blocks,books)
assert len(expected)==240
assert len({(r['scope'],r['arm'],r['selection'],r['deleted']) for r in expected})==120
assert len(render(expected))>100 and markdown(expected).count('\n')==242
# Faults are actual alternate implementations injected at pipeline hooks.
def broken_weight(blocks,scope,deleted,law):return weights(blocks,scope,deleted,'allocation')
def broken_rank(rows,target):
    v=place(rows,target)
    if v['q'] is not None:v['q']=Fraction(0)
    return v
def broken_quantile(rows,target):
    v=place(rows,target)
    if v['band'] is not None:v['band']=[v['band'][1],v['band'][1]]
    return v
reference=render(expected)
assert render(report(blocks,books,weight_fn=broken_weight))!=reference
assert render(report(blocks,books,reducer=broken_rank))!=reference
assert render(report(blocks,books,reducer=broken_quantile))!=reference
assert markdown(expected)!=markdown(expected).replace('scope','bad',1)
open('results/r63_english_outlier_leverage_redteam_20261030/REPORT_CONTROLS.json','w').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','blocks':len(blocks),'originals':2*len(blocks),'tables':120,'weight_rows':len(expected),'actual_injected_faults':['weight','rank','quantile'],'limitations':['No injected coordinate reducer or identity fault exercised through actual full pipeline.','Markdown mutation is not injected through the report writer/comparator.','No bootstrap consumer or independent report reconstruction yet.']},indent=2)+'\n')
print('PASS partial actual report')

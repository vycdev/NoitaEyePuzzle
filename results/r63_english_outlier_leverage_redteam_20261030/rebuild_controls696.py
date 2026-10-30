import json,datetime
from consumer696 import report,render,markdown,book_distributions
from rebuild696 import rebuild,rebuild_books
books=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
blocks=[]
for i in range(4096):
 book=books[i%9];lang='en' if i%9<3 else 'fi'
 blocks.append({'trial':i,'book':book,'language':lang,'R_6_3':{'value':None if i%79==0 else (32.51 if i%17==0 else 30 if i%4 else 40),'corner':i%3==0},'K0':{'value':None if i%71==0 else (-.025 if i%13==0 else -.1 if i%4 else .1),'corner':i%5==0}})
a=report(blocks,books);b=rebuild(blocks,books);assert render(a)==render(b);assert markdown(a)==markdown(b);assert render(book_distributions(blocks,books))==render(rebuild_books(blocks,books))
open('results/r63_english_outlier_leverage_redteam_20261030/REBUILD_CONTROLS.json','w').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','blocks':4096,'rows':8192,'comparisons':len(a),'json_and_markdown_exact':True,'limitations':'Synthetic only; no bootstrap rebuild or pilot reconstruction yet.'},indent=2)+'\n')
print('PASS independent 120-table synthetic rebuild')

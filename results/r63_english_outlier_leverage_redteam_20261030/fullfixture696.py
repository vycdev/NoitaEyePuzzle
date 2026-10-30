import json,datetime,pathlib
from fractions import Fraction
from consumer696 import report,save_report
# Full 4096-block, 8192-original fixture, unequal book allocations.
blocks=[]
for i in range(4096):
 book=1400 if i<3000 else 1342
 low=(i<1800 if i<3000 else i<3050)
 blocks.append({'trial':i,'book':book,'language':'en','R_6_3':{'value':30 if low else 40,'corner':True},'K0':{'value':-.1 if low else .1,'corner':True}})
r=report(blocks,[1400,1342,5186,11940,13691,13920,36190,7000,45046]);D=pathlib.Path('results/r63_english_outlier_leverage_redteam_20261030/generated/fullfixture');save_report(r,D)
serialized=json.loads((D/'tables.json').read_text());assert len(serialized)==240
pick=lambda law:next(t for t in serialized if t['scope']=='en' and t['arm']=='R_6_3' and t['selection']=='corner' and t['deleted'] is None and t['law']==law)
a,b=pick('allocation'),pick('equal');expected1=Fraction(1850,4096);expected2=(Fraction(3,5)+Fraction(50,1096))/2
assert Fraction(a['q'])==expected1 and Fraction(b['q'])==expected2 and expected1>Fraction(2,5)>expected2
md=(D/'tables.md').read_text();assert str(expected1) in md and str(expected2) in md
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','originals':8192,'blocks':4096,'allocation_q':str(expected1),'equal_book_q':str(expected2),'json_and_markdown_contain_values':True,'limitation':'Full model data path, physical controls, independent rebuild and bootstrap remain incomplete.'}
open('results/r63_english_outlier_leverage_redteam_20261030/FULLFIXTURE.json','w').write(json.dumps(out,indent=2)+'\n');print('PASS 8192 reversal in actual writer')

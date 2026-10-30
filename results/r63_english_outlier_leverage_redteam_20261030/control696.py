import json,datetime
from fractions import Fraction
from consumer696 import place,render,allocation,equal_book
p='results/r63_english_outlier_leverage_redteam_20261030/'
# 8192 rows: compare rank of target 0 against rank 2/5.
rows=[('A',-1)]*3600+[('A',1)]*2400+[('B',-1)]*100+[('B',1)]*2092
assert len(rows)==8192
x=place(allocation(rows),0);y=place(equal_book(rows),0)
assert x['q']==Fraction(3700,8192) and y['q']==(Fraction(3,5)+Fraction(100,2192))/2
assert x['q']>Fraction(2,5)>y['q']
# Equal book composition yields exactly zero change.
z=[('A',-1)]*3000+[('A',1)]*3000+[('B',-1)]*1096+[('B',1)]*1096
assert place(allocation(z),0)['q']==place(equal_book(z),0)['q']==Fraction(1,2)
# 40 values: upper 97.5% is rank 39; deleting the low value changes n.
base=[('A',-2)]+[('B',0)]*38+[('B',2)]
a=place(allocation(base),1);b=place(allocation([r for r in base if r[0]!='A']),1)
assert a['band']==[ -2,0] and not a['inside'] and b['band']==[0,2] and b['inside']
assert place([(0,Fraction(1)),(1,Fraction(1)),(None,Fraction(2))],0)['q']==Fraction(1,4)
assert place([],0)['q'] is None
assert place([(float('inf'),Fraction(1))],0)['band']==[float('inf')]*2
# Exercise actual JSON renderer, and ensure mutation is observed by the comparator.
reference=render({'q':x['q'],'inside':x['inside']})
mutant=render({'q':y['q'],'inside':x['inside']})
assert reference!=mutant
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','allocation_reversal':{'rows':len(rows),'allocation_q':str(x['q']),'equal_book_q':str(y['q'])},'zero_change_q':'1/2','deletion':{'before_band':a['band'],'after_band':b['band'],'before_n':40,'after_n':39},'renderer_mutant_caught':True,'limitations':['This is not the complete required fixture suite or full report pipeline.','Only a renderer output difference was checked; required injected faulty implementations and identity checks are not complete.']}
open(p+'CONTROLS_PARTIAL.json','w').write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))

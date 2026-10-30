import sys,json,re
import split702 as s
import numpy as np
rows=[]
for block in range(1024):
 for role in s.ROLES:
  v=np.zeros((64,2,2),dtype=int);v[:,:,0]=2
  if role=='DICE24': v[0,1,1]=1
  rows.append({'block':block,'id':role,'trial':block,'language':['en','fi'][block%2],'book':{'id':block%9},'replica':block%4,'source_hash':str(block),'v':v.tolist()})
a=s.summary(rows,2000); text=s.full_markdown(a); parsed=json.loads(json.dumps(a,sort_keys=True)); assert parsed==a
b=s.summary(json.loads(json.dumps(rows[::-1])),2000); assert b==parsed and s.full_markdown(b)==text
# Independent consumer parses rendered top table and checks source arithmetic.
lines=text.splitlines(); values={}
for line in lines:
 cells=[x.strip() for x in line.strip('|').split('|')]
 if len(cells)==4 and cells[0] in s.ROLES: values[cells[0]]=tuple(map(float,cells[1:]))
assert values=={'DICE24':(1.,1.,0.),'DP24':(0.,0.,0.),'K0':(0.,0.,0.)}
assert parsed['contrasts']['DICE24-DP24']['integer_sums']=={'total':1024,'equal':1024,'unequal':0}
s.dump(s.P/'RENDER_CONTROLS.json',{'blocks':1024,'roles':3,'draws':2000,'canonical_json_and_reversed_order':'PASS','markdown_independent_top_table':'PASS','all_sections_stable':'PASS','scope':'one equal-token plant; companion unequal and zero allocations in CONSUMER_CONTROLS'})

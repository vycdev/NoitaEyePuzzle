from m102_1181_common import *
old=read(R/'A1_1181.json');new=read(R/'A1V2_1181.json');rows=[]
for a,b in zip(old,new):
 assert a['name']==b['name'];best=b if b['verdict']=='WITNESS' else a if a['verdict']=='WITNESS' else b
 rows.append(best|dict(initial_verdict=a['verdict'],v2_verdict=b['verdict'],scope='Literal witness retained across positive-builder revisions. CAP never invalidates an existing legal witness.'))
write(R/'A1_FINAL1181.json',rows)
clock('stage1_final_admission',counts=dict(collections.Counter(x['verdict'] for x in rows)))
checkpoint('stage1 final witnesses and conservative eight-axis novelty review')

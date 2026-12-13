from test import *

def read(name):
    return [list(map(int,x.split())) for x in (B/(name+'.out')).read_text().splitlines()]

for a,b in [('classes','enumerate'),('classgrid','gridverify'),('free','freecheck')]:
    assert (B/(a+'.out')).read_bytes()==(B/(b+'.out')).read_bytes()
grid=[x for x in read('classgrid') if x[1]!=-1]
a=read('local');b=read('localcheck')
assert [x[:3] for x in a]==grid==[x[:3] for x in b]
assert all(x[3] and y[3] for x,y in zip(a,b))
(O/'local.json').write_text(json.dumps([[r//50,r%50+1,p,s,i,y[3]] for (r,p,s,i),y in zip(a,b)])+'\n')
free=read('free')
assert len(free)==100 and all(r==x[0] and len(x)==5+x[3]+x[4] and not x[4] for r,x in enumerate(free))
d=json.loads((O/'relax.json').read_text())
for l in range(2):
    assert sum(sum(x[1:5]) for x in free[l*50:l*50+50])==d[l*9+4]['starts']
(O/'free.json').write_text(json.dumps(free)+'\n')
print('local',len(grid),'free',[sum(x[j] for x in free) for j in range(1,5)])

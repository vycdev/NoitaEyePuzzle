from screen import KEY, inputs, OUT, time, json
from subprocess import check_output
from collections import Counter
start=time.monotonic()
keys=[a.replace('01.png','0*.png') for a in KEY[0][:2]]
keys+= [k.split('/')[-1] for k in keys]
assert list(map(len,keys))==[37,37,26,15]
def run(rows):
    inp=' '.join(keys)+'\n'+' '.join(str(x) for r in rows for x in [len(r),*r])
    return [list(map(int,l.split())) for l in check_output(['generated/work_W650/groups'],input=inp,text=True).splitlines()]
# Place one nonzero-scale reversed basename plant in all nine lengths.
rows=inputs()[1]
plant=[]
for row in rows:
    order=[3,9,5,0,1,7,6,8,2,4]
    p=[]
    for j in order:
        b=KEY[j][1].split('/')[-1]
        for d,t in enumerate(range(j,len(row),10)):
            p.append(((7*t+1)%30+37*ord(b[(11-d)%len(b)])+14)%83)
    plant.append(p)
# Confine control to the actual plant setting for checking the bound.
def verify():
    from itertools import combinations
    for row in plant:
        q,r=divmod(len(row),10)
        ok=False
        for high in combinations(range(10),r):
            for wall in set(range(10))-set(high):
                t=0; ranks=set()
                for j in range(10):
                    for y in range(q+(j in high)):
                        ch=keys[3][(11-y)%15]
                        if j!=wall and ch!='*': ranks.add((row[t]-37*ord(ch)-14)%83)
                        t+=1
                if ranks<=set(range(30)):ok=True;break
            if ok:break
        assert ok
verify()
# Run the two compiled implementations on the plant by passing just
# its single setting through the same loops.
def positive():
    inp=' '.join(keys)+'\n'+' '.join(str(x) for r in plant for x in [len(r),*r])
    line=check_output(['generated/work_W650/groups','positive'],input=inp,text=True)
    a=list(map(int,line.split()))
    assert len(a)==5 and max(a)<=30
    return a
pos=positive()
res=run(rows)
assert len(res)==19090 and all(len(r)==5 for r in res)
obj=dict(minima=list(map(min,zip(*res))),hist=[dict(Counter(r)) for r in zip(*res)],
         common={k:min(sum(max(0,x-k) for x in line) for line in res) for k in (30,45)},
         plant=pos,seconds=time.monotonic()-start)
print({k:v for k,v in obj.items() if k!='hist'})
(OUT/'groups.json').write_text(json.dumps(obj)+'\n')

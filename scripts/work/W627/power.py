"""Generate N controls in the exact main-test draw order, pipe to C++."""
from trial import MENU, draw, load, books, OUT, BULK
from audit import plant
from collections import Counter
import json,time,subprocess
start=time.perf_counter()
rows=[bytes(x[1:]) for x in load().values()]
ke=list(books())
prev=json.loads((OUT/'trial.json').read_text())
audit=json.loads((OUT/'audit.json').read_text())
p=subprocess.Popen([str(BULK/'power')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
results=[]
for i in range(-1,104):
    if i==-1:
        packet=rows
        arm='N'
    elif i<80:
        packet=plant(ke[(i//8+i%2)%2],MENU[i])[1]
        arm='pos-'+str(i)
    else:
        packet=list(draw(rows,i-80,'negative'))
        arm='neg-'+str(i-80)
    p.stdin.write(b''.join(packet))
    for j in range(199):p.stdin.write(b''.join(draw(packet,j,arm)))
    p.stdin.flush()
    scores=list(map(int,p.stdout.readline().split()))
    null=list(map(int,p.stdout.readline().split()))
    assert len(scores)==80 and len(null)==199
    observed=max(scores)
    winners=[j for j,x in enumerate(scores) if x==observed]
    if i==-1:
        assert scores==[r['score'] for r in prev['records']] and null==prev['null']
        continue
    if i<80:
        assert observed==135 and i in winners and len(winners)==audit['plants'][i][0]
    results.append(dict(observed=observed,winners=winners,null=Counter(null),
                        numerator=1+sum(x>=observed for x in null)))
    if i%20==0:print(i,time.perf_counter()-start,flush=True)
p.stdin.close()
assert p.wait()==0
for group in [results[:80],results[80:]]:
    print('hits',sum(r['numerator']<=10 for r in group),len(group))
print('identified',[sum(len({MENU[w][k] for w in r['winners']})==1 for r in results[:80]) for k in range(5)])
seconds=time.perf_counter()-start
print(seconds)
(OUT/'power.json').write_text(json.dumps(dict(results=results,seconds=seconds))+'\n')

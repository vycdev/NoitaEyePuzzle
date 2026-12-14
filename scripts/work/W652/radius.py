from bound import *
from math import prod
start=time.monotonic()
base=json.loads((O/'bound.json').read_text())
d=json.loads((O/'distance.json').read_text())
assert not d['survivors']
limit=[3 if i in (4,5,6) else 2 for i in range(9)]
ok=set(tuple(row[:4]) for row in base['pairs'])
checks=[(a,b,i,j) for a,b in it.combinations(range(9),2) for i in range(limit[a]) for j in range(limit[b]) if max(i,j)==2]
checks.sort(key=lambda t:(-sum(i==2 for i in t[2:]),t))
args=[str(D/'cross'),*[str(D/(k+'.pool')) for k in names],*[str(D/(k+'.two')) for k in names[4:7]]]
report={'tests':[]}
def run():
    with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for edge in checks:
            print(*edge,file=proc.stdin,flush=True)
            row=list(map(int,proc.stdout.readline().split()))
            assert tuple(row[:4])==edge
            if row[-1]>=0:ok.add(edge)
            print(row,round(time.monotonic()-start,2),flush=True)
            report['tests'].append(row)
        proc.stdin.close()
        assert proc.wait()==0
run()
# Cost vectors surviving the earlier exact low-cost clique tests.
def permitted(v):
    clipped=tuple(min(i,2) for i in v)
    total=sum(clipped)
    if total<15:return False
    if total==15:
        if v[4]<3 or not any(tuple(t)==clipped and n>0 for t,n in d['counts']):return False
    return True
def valid(v):
    return permitted(v) and all(v[a]==limit[a] or v[b]==limit[b] or (a,b,v[a],v[b]) in ok for a,b in it.combinations(range(9),2))
stats=Counter()
for v in it.product(*(range(l+1) for l in limit)):
    if valid(v):stats[sum(v)]+=1
# Independent enumeration starts from every subset of panels made free,
# and extends only compatible assignments among those still constrained.
def visit(todo,v):
    if not todo:
        if permitted(v):secondary[sum(v)]+=1
        return
    a=todo[-1]
    for i in range(limit[a]):
        if all((a,b,i,v[b]) in ok for b in range(a+1,9) if v[b]!=limit[b]):
            v[a]=i
            visit(todo[:-1],v)
            v[a]=limit[a]
secondary=Counter()
for mask in range(512):visit(list(ones(mask)),limit.copy())
assert secondary==stats
report.update(costs=stats,minimum=min(stats),vectors=prod(l+1 for l in limit),seconds=time.monotonic()-start)
print(report['minimum'])
(O/'radius.json').write_text(json.dumps(report)+'\n')

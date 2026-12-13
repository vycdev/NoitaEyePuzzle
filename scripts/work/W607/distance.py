from trial import OUT,ABC,S,RULES,emit,parse,parts,rng,sources
from audit import wire
import time,subprocess,json
from itertools import product

def run(Y):
    data=' '.join(map(str,[r for y in Y for r in [len(y)]+y]))
    lines=subprocess.check_output(['generated/work_W607/distance'],input=data,text=True)
    return [list(map(int,l.split())) for l in lines.splitlines()]

def controls():
    k,_=sources()
    plants=json.loads((OUT/'trial.json').read_text())['plants']
    checks=[]
    for rule in RULES:
        for j,p,n,h in plants['FI'+rule]:
            y=emit(k['FI'][j-1][p:p+n],rule)
            bad=y[:]
            x,v=parts(y[h],rule[0])
            bad[h]=4*x+(v+1)%4 if rule[0]=='A' else x+20*((v+1)%4)
            checks.extend([(RULES.index(rule),0,y),(RULES.index(rule),1,bad)])
    for (m,c,_),v in zip(checks,run([w for m,c,w in checks])):
        assert v[[0,2,4,5,7,9][m]]==c
    tiny=[rng('dist',i).choices(range(83),k=3) for i in range(1,25)]
    actual=run(tiny)
    for rule,k in zip(RULES,[0,2,4,5,7,9]):
        allv=[emit(t,rule) for t in product(ABC+S,repeat=3)]
        for y,w in zip(tiny,actual):
            best=min(sum(r!=v for r,v in zip(y,z)) for z in allv)
            assert w[k]<=best and (rule[1]=='C' or w[k]==best)

if __name__=='__main__':
    tic=time.perf_counter()
    controls()
    Y=wire()[1]
    result=run(Y)
    print(result,list(map(sum,zip(*result))),time.perf_counter()-tic)
    (OUT/'distance.json').write_text(json.dumps(result))

from trial import OUT,src,rng,emit,sources,parts,ABC,S
from audit import wire,cells
from itertools import product
import time,subprocess,json
def packet(y,a,i,n=4096):
    seed=rng('distance'+a,i).getrandbits(32)
    return ' '.join(map(str,[len(y),int(a=='B'),n,seed]+y))+'\n'
def run(q):
    return subprocess.check_output(['generated/work_W607/rotor'],input=''.join(q),text=True).splitlines()
def feasible(y,a,keep):
    slots=[i for i,b in enumerate(keep) if not b]
    match={}
    jobs=[]
    for c in ABC:
        prev=-1;want=0
        for i,r in enumerate(y):
            x,v=cells[a][r]
            if keep[i] and x==c:
                jobs.extend([(prev,i)]*((v-want)%4))
                want=v+1;prev=i
    def add(j,seen):
        l,h=jobs[j]
        for k in slots:
            if l<k<h and k not in seen:
                seen.add(k)
                if k not in match or add(match[k],seen):
                    match[k]=j
                    return True
        return False
    return all(add(j,set()) for j in range(len(jobs)))
def verify(y,a,line):
    l,u,score,mask,*p=line.split()
    p=list(map(int,p))
    assert len(y)==len(mask)==len(p) and min(p)>=0
    assert feasible(y,a,list(map(int,mask)))
    val=sum(p)+sum(max(0,4096-w) for w,r in zip(p,y) if r>=80)
    for c in ABC:
        dp=[0]*4
        for r,w in zip(y[::-1],p[::-1]):
            dp=[max(dp[s],dp[(s+1)%4]-w+4096*(cells[a][r]==(c,s))) for s in range(4)]
        val+=dp[0]
    assert val==int(score)
    assert len(y)-val//4096==int(l)<=int(u)==mask.count('0')
    return dict(bound=[int(l),int(u)],dual=val,keep=mask,prices=p)
def controls():
    k,_=sources()
    plants=json.loads((OUT/'trial.json').read_text())['plants']
    for a in 'AB':
        tiny=[rng('dist',i).choices(range(83),k=3) for i in range(1,25)]
        allz=[emit(t,a+'C') for t in product(ABC+S,repeat=3)]
        flags=run([packet(y,a,i,0) for i,y in enumerate(tiny,1)])
        lines=run([packet(y,a,i,256) for i,y in enumerate(tiny,1)])
        for y,f,line in zip(tiny,flags,lines):
            for m,flag in enumerate(f):
                keep=[m>>i&1 for i in range(3)]
                ok=any(all(not b or r==s for b,r,s in zip(keep,y,z)) for z in allz)
                assert ok==bool(int(flag))==feasible(y,a,keep)
            l,u=verify(y,a,line)['bound']
            assert l<=min(sum(r!=s for r,s in zip(y,z)) for z in allz)<=u
        damaged=[]
        for j,p,n,h in plants['FI'+a+'C']:
            y=emit(k['FI'][j-1][p:p+n],a+'C')
            x,v=parts(y[h],a)
            y[h]=cells[a].index((ABC[x],(v+1)%4))
            damaged.append(y)
        for y,line in zip(damaged,run([packet(y,a,i) for i,y in enumerate(damaged,1)])):
            assert verify(y,a,line)['bound']==[1,1]
if __name__=='__main__':
    tic=time.perf_counter()
    controls()
    print('checks pass',flush=True)
    Y=wire()[1]
    result={}
    for a in 'AB':
        result[a]=[verify(y,a,l) for y,l in zip(Y,run([packet(y,a,i) for i,y in enumerate(Y,1)]))]
        intervals=[w['bound'] for w in result[a]]
        print(a,intervals,list(map(sum,zip(*intervals))),flush=True)
    (OUT/'rotor.json').write_text(json.dumps(result))
    print(time.perf_counter()-tic)

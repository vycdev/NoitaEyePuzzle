"""Simultaneous arbitrary-chart and 45-symbol bounds for affine shifts."""
from affine import G,vectors
from trial import OUT,inputs,SIZE,MENU,path
import os,json,time,subprocess,random
from collections import Counter,defaultdict

def main():
    start=time.monotonic()
    os.environ['TMPDIR']=str(G)
    subprocess.run(['clang++','-O3','-std=c++17','scripts/work/W630/large.cpp','-o',G/'large45'],check=True)
    proc=subprocess.Popen([G/'large45','distinct','short'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def run(groups,mod=83,size=45):
        print(mod,size,len(groups),*(bin(x)[2:] for x in groups),file=proc.stdin,flush=True)
        a,b,c,d,e,f,g,h=proc.stdout.readline().split()
        return int(a),int(e),int(b)+int(f),max(int(c),int(g))
    rng=random.Random(630)
    for i in range(24):
        A=rng.sample(range(83),45)
        groups=[sum(1<<((x-j)%83) for x in rng.sample(A,20)) for j in range(10)]
        assert run(groups)[:2]==(1,1)
    import itertools
    for _ in range(120):
        gs=[set(rng.sample(range(7),rng.randrange(1,6))) for _ in range(4)]
        k=rng.randrange(2,7)
        expected=any(len({(v+s)%7 for group,s in zip(gs,(0,)+seq) for v in group})<=k
                     for seq in itertools.permutations(range(1,7),3))
        assert run([sum(1<<x for x in g) for g in gs],7,k)[:2]==(expected,expected)
    packet=b''.join(inputs()[1])
    def groups_of(v):
        byrank=[0]*83
        byshift=[0]*83
        check=defaultdict(set)
        for g,z in zip(packet,v):
            byshift[z]|=1<<g
            byrank[g]|=1<<z
            check[z].add(g)
        high=max(bin(x).count('1') for x in byshift)
        assert high==max(map(len,check.values()))
        return high,tuple(sorted(byrank,key=lambda x:bin(x).count('1'),reverse=True)[:10])
    def from_k(k):
        raw=[d for n in SIZE for _,d in path(n,k)]
        return bytes((d-raw[0])%83 for d in raw)
    for k in MENU:
        high,gs=groups_of(from_k(k))
        assert high>45 or run(gs)[:2]==(0,0)
    slopes=vectors()
    vec=Counter()
    height_high=Counter()
    for (H,C),count in slopes.items():
        height_high[groups_of(H)[0]]+=count
        for r in range(83):
            v=bytes((a*r+b)%83 for a,b in zip(H,C))
            vec[v]+=count
    assert len(vec)==33118 and sum(vec.values())==67230
    high=Counter()
    jobs=defaultdict(list)
    for ix,(v,mult) in enumerate(vec.items()):
        h,gs=groups_of(v)
        if h>45:
            high['distinct']+=1
            high['declared']+=mult
        else:
            jobs[gs].append((ix,mult))
    print('start',time.monotonic()-start,high,height_high,len(jobs),flush=True)
    summaries=defaultdict(Counter)
    unresolved=[]
    begin=time.monotonic()
    for i,(gs,entries) in enumerate(jobs.items()):
        if time.monotonic()-begin>=2400:
            status='unrun'
            nodes=depth=0
        else:
            p,q,nodes,depth=run(gs)
            status='excluded' if p==q==0 else 'possible' if p==q==1 else 'unknown'
        tab=summaries[status]
        tab['jobs']+=1
        tab['distinct']+=len(entries)
        tab['declared']+=sum(m for ix,m in entries)
        tab['nodes']+=nodes
        tab['maxdepth']=max(tab['maxdepth'],depth)
        if status!='excluded':
            unresolved.extend(ix for ix,m in entries)
        if (i+1)%2000==0:
            print(i+1,round(time.monotonic()-begin,1),len(unresolved),flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    assert high['declared']+sum(x['declared'] for x in summaries.values())==67230
    result=dict(seconds=time.monotonic()-start,height=height_high,single=high,summaries=summaries)
    print(result)
    result['unresolved_indices']=sorted(unresolved)
    (OUT/'family.json').write_text(json.dumps(result))
if __name__=='__main__':
    main()

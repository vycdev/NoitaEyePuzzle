"""Revisit surviving or capped affine cases by projected union costs."""
from affine import G,vectors
from trial import inputs,OUT
import subprocess,json,time,random,itertools,os
from collections import Counter

def main(extend=False):
    start=time.monotonic()
    os.environ['TMPDIR']=str(G)
    subprocess.run(['clang++','-std=c++17','-O3','scripts/work/W630/hard.cpp','-o',G/'hard'],check=True)
    proc=subprocess.Popen([G/'hard']+(['extend'] if extend else []),text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def run(groups,mod=83,size=45,limit=None):
        if limit is None:
            limit=12 if extend else 10
        print(mod,size,len(groups),limit,*(bin(x)[2:] for x in groups),file=proc.stdin,flush=True)
        a,b,c,d=map(int,proc.stdout.readline().split())
        return a,c,b+d
    rng=random.Random(630)
    for i in range(24):
        A=rng.sample(range(83),45)
        groups=[sum(1<<((x-j)%83) for x in rng.sample(A,20)) for j in range(83)]
        assert run(groups)[:2]==(1,1)
    tiny=Counter()
    for _ in range(120):
        gs=[set(rng.sample(range(7),rng.randrange(1,6))) for _ in range(4)]
        k=rng.randrange(2,7)
        expected=any(len({(v+s)%7 for group,s in zip(gs,(0,)+seq) for v in group})<=k
                     for seq in itertools.permutations(range(1,7),3))
        assert run([sum(1<<x for x in g) for g in gs],7,k,4)[:2]==(expected,expected)
        tiny[expected]+=1
    print('controls',tiny,flush=True)
    # Keep vector insertion order identical to family.py.
    vec=Counter()
    for (H,C),count in vectors().items():
        for r in range(83):
            v=bytes((a*r+b)%83 for a,b in zip(H,C))
            vec[v]+=count
    assert len(vec)==33118
    wire=b''.join(inputs()[1])
    path=OUT/('hard.json' if extend else 'family.json')
    if not path.exists():
        print('Waiting for family.json',flush=True)
    while not path.exists():
        time.sleep(5)
    residual=set(json.loads(path.read_text())['remaining' if extend else 'unresolved_indices'])
    counts=Counter()
    nodes=0
    left=[]
    begin=time.monotonic()
    for ix,(v,mult) in enumerate(vec.items()):
        if ix not in residual:
            continue
        if time.monotonic()-begin>(600 if extend else 900):
            status='unrun'
        else:
            groups=[0]*83
            for y,z in zip(wire,v):
                groups[y]|=1<<z
            groups.sort(key=lambda x:bin(x).count('1'),reverse=True)
            a,b,n=run(groups)
            nodes+=n
            status='excluded' if a==b==0 else 'possible' if a==b==1 else 'unknown'
        if status!='excluded':
            left.append(ix)
        counts[status]+=1
        counts[status+'_declarations']+=mult
        if sum(counts[x] for x in ('excluded','possible','unknown','unrun'))%100==0:
            print(round(time.monotonic()-begin,1),counts,flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    result=dict(seconds_including_wait=time.monotonic()-start,search_seconds=time.monotonic()-begin,
                tiny=tiny,nodes=nodes,counts=counts,remaining=left)
    print(result['search_seconds'],nodes,counts)
    (OUT/('extend.json' if extend else 'hard.json')).write_text(json.dumps(result))
if __name__=='__main__':
    import sys
    main('--extend' in sys.argv)

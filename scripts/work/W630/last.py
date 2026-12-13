"""One capped vector: greedy subset choice by worst overlap."""
from affine import G
from trial import OUT,inputs,SIZE,path
import random,json,time,subprocess,itertools,os

def vector(index):
    slopes=set()
    seen=set()
    for w in range(1,136):
        for a,s in itertools.product((0,1),(1,-1,0)):
            base=[]
            for law in range(2):
                k=(w,a,s,law)
                seq=[z for n in SIZE for _,z in path(n,k)]
                base.append(bytes((v-seq[0])%83 for v in seq))
            if tuple(base) in slopes:
                continue
            slopes.add(tuple(base))
            for r in range(83):
                v=bytes((r*x+y)%83 for x,y in zip(*base))
                if v not in seen and len(seen)==index:
                    return [w,a,s,r],v
                seen.add(v)
        path.cache_clear()
    raise AssertionError

def order(groups,num=12):
    allbits=(1<<83)-1
    count=lambda x:bin(x).count('1')
    sizes=list(map(count,groups))
    growth=sizes.copy()
    left=set(range(83))
    result=[]
    while len(result)<num:
        j=max(left,key=lambda i:(growth[i],sizes[i],-i))
        left.remove(j)
        result.append(j)
        g=groups[j]
        rotations=[((g<<t)|(g>>(83-t)))&allbits for t in range(1,83)]
        for i in left:
            growth[i]=min(growth[i],sizes[i]-max(count(x&groups[i]) for x in rotations))
    return [groups[i] for i in result+sorted(left)]

def main(bijection=False):
    start=time.monotonic()
    os.environ['TMPDIR']=str(G)
    subprocess.run(['clang++','-std=c++17','-O3','scripts/work/W630/hard.cpp','-o',G/'last'],check=True)
    proc=subprocess.Popen([G/'last','extend','last']+(['both'] if bijection else []),text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def run(groups,mod=83,size=45,limit=12):
        print(mod,size,len(groups),limit,*(bin(x)[2:] for x in groups),file=proc.stdin,flush=True)
        return list(map(int,proc.stdout.readline().split()))
    rng=random.Random(630)
    for i in range(24):
        A=rng.sample(range(83),45)
        groups=[sum(1<<((x-j)%83) for x in rng.sample(A,20)) for j in range(83)]
        assert run(groups)[::2]==[1,1]
    for _ in range(120):
        gs=[set(rng.sample(range(7),rng.randrange(1,6))) for _ in range(4)]
        k=rng.randrange(2,7)
        expected=any(len({(v+s)%7 for group,s in zip(gs,(0,)+seq) for v in group})<=k
                     for seq in itertools.permutations(range(1,7),3))
        assert run([sum(1<<x for x in g) for g in gs],7,k,4)[::2]==[expected]*2
    index,=json.loads((OUT/'extend.json').read_text())['remaining']
    schedule,v=vector(index)
    groups=[0]*83
    for g,z in zip(b''.join(inputs()[1]),v):
        groups[g]|=1<<z
    if bijection:
        for i in range(24):
            A=rng.sample(range(7),4)
            labels=rng.sample(range(7),7)
            small=[sum(1<<((x-j)%7) for x in rng.sample(A,3)) for j in labels]
            assert run(small,7,4,4)[::2]==[1,1]
        records=[]
        for n in (12,14,16):
            val=run(order(groups,n),83,45,n)
            records.append([n,*val])
            print(n,val,flush=True)
            if val[::2]!=[1,1]: break
        proc.stdin.close()
        assert proc.wait()==0
        report=dict(seconds=time.monotonic()-start,index=index,schedule=schedule,records=records)
        (OUT/'both.json').write_text(json.dumps(report))
        return
    groups=order(groups)
    print(index,schedule,list(map(lambda x:bin(x).count('1'),groups[:12])),flush=True)
    answer=run(groups)
    proc.stdin.close()
    assert proc.wait()==0
    report=dict(seconds=time.monotonic()-start,index=index,schedule=schedule,answer=answer)
    print(report)
    (OUT/'last.json').write_text(json.dumps(report))
if __name__=='__main__':
    import sys
    main("--both" in sys.argv)

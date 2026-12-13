"""Larger-alphabet union bounds. No reconstruction of translations."""
from affine import G
from trial import OUT,inputs,MENU,path,reference
from collections import defaultdict, Counter
import os,json,time,itertools,subprocess,random

def main(distinct=False):
    start=time.monotonic()
    os.environ['TMPDIR']=str(G)
    subprocess.run(['clang++','-O3','-std=c++17','scripts/work/W630/large.cpp','-o',G/'large'],check=True)
    rng=random.Random(630)
    proc=subprocess.Popen([G/'large']+(['distinct'] if distinct else []),text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def run(mod,size,groups):
        masks=[bin(sum(1<<j for j in g))[2:] for g in groups]
        print(mod,size,len(groups),*masks,file=proc.stdin,flush=True)
        a,b,c,d,e,f,g,h=proc.stdout.readline().split()
        assert a==e or '-1' in (a,e)
        return [[int(a),int(b),int(c),float(d)],[int(e),int(f),int(g),float(h)]]
    tiny=Counter()
    for _ in range(120):
        groups=[set(rng.sample(range(7),rng.randrange(1,6))) for _ in range(4)]
        k=rng.randrange(2,7)
        expected=any(len({(v+s)%7 for group,s in zip(groups,(0,)+seq) for v in group})<=k
                     for seq in itertools.product(range(7),repeat=3) if not distinct or len({0,*seq})==4)
        assert all(x[0]==int(expected) for x in run(7,k,groups))
        tiny[expected]+=1
    for _ in range(24):
        A=rng.sample(range(83),45)
        groups=[{(x-j*int(distinct))%83 for x in rng.sample(A,20)} for j in range(10)]
        assert all(x[0]==1 for x in run(83,45,groups))
    rows=inputs()[1]
    packet=b''.join(rows)
    cases=defaultdict(list)
    for i,k in enumerate(MENU):
        v=bytes(z%83 for row in rows for _,z in path(len(row),k))
        assert v==bytes(z%83 for row in rows for _,z in sorted(reference(len(row),k)))
        cases[v].append(i)
    receipt=[]
    if distinct:
        records=json.loads((OUT/"large.json").read_text())["records"]
        keep=[x["ids"] for x in records if x["result"] and any(v[0]!=0 for v in x["result"])]
    for shifts,ids in cases.items():
        if distinct and ids not in keep:
            continue
        byshift=defaultdict(set)
        byglyph=[set() for _ in range(83)]
        for y,z in zip(packet,shifts):
            byshift[z].add(y)
            byglyph[y].add(z)
        high=max(map(len,byshift.values()))
        assert high==max(sum(any(z==a and g==b for a,b in zip(shifts,packet))
                              for g in range(83)) for z in set(shifts))
        groups=sorted(byglyph,key=len,reverse=True)[:10]
        outcome=run(83,45,groups) if high<=45 else None
        print(ids,high,outcome,flush=True)
        receipt.append(dict(ids=ids,high=high,sizes=list(map(len,groups)),result=outcome))
    proc.stdin.close()
    assert proc.wait()==0
    (OUT/('distinct.json' if distinct else 'large.json')).write_text(json.dumps(dict(seconds=time.monotonic()-start,tiny=tiny,records=receipt)))
if __name__=='__main__':
    import sys
    main('--distinct' in sys.argv)

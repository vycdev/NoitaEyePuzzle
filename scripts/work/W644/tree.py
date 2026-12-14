from punctuation import prefix,packet,BULK,OUT,physical,load_books,LENGTHS,palette
from itertools import product
from collections import Counter
import subprocess, hashlib, random, json

def brute(wire,d,s):
    choices=[(a,b) for a,b in product(range(1,d+1),repeat=2)
             if (a<=b if s>0 else a!=b or a==1)]
    hist=Counter()
    allowed=set(palette)
    for r in product(choices,repeat=5):
        seq=[[0]*9 for _ in range(d)]
        for t in range(max(LENGTHS)):
            a,b=r[t%5]
            v=[(y[t]-seq[-a][i]-s*seq[-b][i])%83 for i,y in enumerate(wire) if t<len(y)]
            if not any(all((z-v[0]+x)%83 in allowed for z in v) for x in palette):
                hist[t]+=1
                break
            # Keep indices fixed even after a shorter panel has ended.
            seq.append([(y[t]-seq[-a][i]-s*seq[-b][i])%83 if t<len(y) else 0
                        for i,y in enumerate(wire)])
        else:hist[136]+=1
    return hist

def parse(line):
    s,done,visits,total,elapsed,*hist=line.split()
    assert len(hist)==137
    bins={t:int(c) for t,c in enumerate(hist) if int(c)}
    if int(done):assert sum(bins.values())==int(total)
    return dict(sign=int(s),complete=bool(int(done)),visits=int(visits),total=int(total),
                seconds=float(elapsed),bins=bins)

def controls():
    rng=random.Random(int(hashlib.sha256(b'W644|tree|1').hexdigest(),16))
    books=list(load_books().values())
    tests=[]
    expected=[]
    d=2
    for s in (1,-1):
        for j in range(4):
            seed=[rng.randrange(83) for _ in range(d)]
            mask=[rng.randrange(83) for _ in range(136)]
            rule=[(rng.randrange(1,d+1),rng.randrange(1,d+1)) for t in range(5)]
            wire=[]
            for k,n in enumerate(LENGTHS):
                x=list(books[(k+j)%2][k+1][:n])
                if j>=2:x[12+j]=k*9
                h=seed.copy()
                y=[]
                for t,z in enumerate(x):
                    a,b=rule[t%5]
                    y.append((z+mask[t]+h[-a]+s*h[-b])%83)
                    h.append(z)
                wire.append(y)
            tests.append(f'{s} {d}\n'+packet(wire))
            hist=brute(wire,d,s)
            if j<2:assert hist[136]>=1
            expected.append(hist)
    resp=subprocess.check_output([BULK/'tree','test'],text=True,
                                 input=prefix+str(len(tests))+'\n'+''.join(tests))
    assert len(resp.splitlines())==len(tests)
    for line,hist in zip(resp.splitlines(),expected):
        result=parse(line)
        assert result['complete'] and result['bins']==hist
    return sum(map(lambda c:sum(c.values()),expected))

def main():
    ctrl=controls()
    print(ctrl,flush=True)
    data=prefix+packet(physical()[0])
    path=OUT/'tree.json'
    with subprocess.Popen([BULK/'tree'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as worker:
        worker.stdin.write(data)
        worker.stdin.close()
        doc=dict(control_declarations=ctrl,arms=[])
        for line in worker.stdout:
            r=parse(line)
            assert r['total']==(78 if r['sign']==1 else 133)**5
            print(r,flush=True)
            doc['arms'].append(r)
            path.write_text(json.dumps(doc,indent=2)+'\n')
        assert worker.wait()==0 and len(doc['arms'])==2
if __name__=='__main__':main()

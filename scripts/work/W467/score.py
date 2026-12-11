"""Anonymous scorer. No packet provenance or positions as inputs."""
import json,sys,hashlib,time,subprocess
from pathlib import Path
from itertools import product
from functools import lru_cache
G=Path('generated/work_W467')
R=Path('results/work/W467')
TRAIN=(0,3,6)
TEST=(1,2,4,5,7,8)
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def send(proc,train):
    print(3,*(' '.join(map(str,(len(b),*b))) for b in train),file=proc.stdin,flush=True)
    return list(map(int,proc.stdout.readline().split()))
def hold(tapes,raw):
    menu,admit,matched,unused,*roles=raw
    a,b=set(roles[:3]),set(roles[3:])
    def hits(body,u,v):
        return sum(x in u and y in v for d in (2,3,4) for x,y in zip(body,body[d:]))
    fr=[(hits(t,a,b),hits(t,b,a)) for t in tapes]
    delta=[f-r for f,r in fr]
    def rank(d):
        return sum(sum(x*y for x,y in zip(signs,d))>=sum(d) for signs in product([-1,1],repeat=len(d)))
    p=rank(delta)
    g=rank([x+y for x,y in zip(delta[::2],delta[1::2])])
    call=20*p<=64 and sum(f+r for f,r in fr)>=12 and sum(x>0 for x in delta)>=2
    return dict(menu=menu,admit=admit,matched=matched,unused=unused,roles=roles,fr=fr,p=p,g=g,call=call)
def main():
    start=time.monotonic()
    inp=G/'flat.json'
    tapes=json.loads(inp.read_bytes())
    with subprocess.Popen([G/'fit'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        @lru_cache(None)
        def learn(train):
            return send(proc,train)
        records=[]
        for i,t in enumerate(tapes):
            x=learn(tuple(tuple(t[j][24:]) for j in TRAIN))
            assert len(x)==21 and x[0]<=100000000
            records.append([x[0],*(hold([t[j][24:] for j in TEST],x[k:k+10]) for k in (1,11))])
            if i%100==0:print(i,time.monotonic()-start,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    out=G/'fits.json'
    out.write_text(json.dumps(records,separators=(',',':')))
    seal=dict(inputs=sha(inp),outputs=sha(out),distinct=learn.cache_info().misses,seconds=time.monotonic()-start)
    (R/'seal.json').write_text(json.dumps(seal)+'\n')
    print(seal)
if __name__=='__main__':main()

import subprocess,struct
from paths import *

def main():
    t=perf_counter()
    p=load()
    cells,s=details(p)
    obs=trial(p)
    wire=[]
    for v,ix in zip(p,free):wire.extend([len(v),*v,len(ix),*ix])
    n=9999
    wire.append(n)
    for i in range(n):
        wire.extend(struct.unpack('>8I',hashlib.sha256(f'W583|counts|{i}'.encode()).digest()))
    data=subprocess.run(['generated/work_W583/counts'],input=' '.join(map(str,wire)),text=True,
                        stdout=subprocess.PIPE,check=True).stdout.splitlines()
    assert len(data)==n
    print('sample',perf_counter()-t,flush=True)
    dist=Counter()
    rank=Counter()
    tries=[]
    for line in data:
        a=list(map(int,line.split()))
        tries.append(a[:4])
        z=iter(a[4:])
        q=[[next(z) for _ in v] for v in p]
        assert next(z,None) is None
        verify(p,q)
        c,scores=details(q)
        assert c[:16:5]==cells[:16:5] and s[0]==scores[0]
        rank[sum(x>=scores[0] for x in scores)]+=1
        dist[trial(q)]+=1
    tails=[1+sum(y for x,y in dist.items() if x[k]>=v) for k,v in enumerate(obs)]
    lo,hi=sorted(tails)
    result=dict(tails=tails,den=n+1,observed=obs,rank=rank,dist=sorted(dist.items()),
                adjusted=[min(n+1,max(2*lo,x)) for x in tails],
                tries=[sum(x) for x in zip(*tries)],maxtry=max(map(max,tries)),seconds=perf_counter()-t)
    print(result)
    (out/'counts.json').write_text(json.dumps(result)+'\n')

if __name__=='__main__':main()

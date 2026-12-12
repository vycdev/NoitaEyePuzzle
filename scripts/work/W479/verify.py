"""Cross-check extreme draws, directed swaps, tails and bulk receipts."""
import invariant as inv
import cycle
from cv import seeds
from screen import *
from math import ceil

def draws(seed):
    # MT19937-64, scalar recurrence. Reproduce libc++ bounded extraction.
    bits=(1<<64)-1
    mt=[seed]
    for i in range(1,312):
        mt.append((6364136223846793005*(mt[-1]^(mt[-1]>>62))+i)&bits)
    while True:
        for i in range(312):
            x=(mt[i]&0xffffffff80000000)|(mt[(i+1)%312]&0x7fffffff)
            x=mt[i]=mt[(i+156)%312]^(x>>1)^((x&1)*0xb5026f5aa96619e9)
            x^=(x>>29)&0x5555555555555555
            x^=(x<<17)&0x71d67fffeda60000
            x^=(x<<37)&0xfff7eee000000000
            yield x^(x>>43)

def remake(i,case):
    seed=int.from_bytes(hashlib.sha256(f'W479|invariant-{i}|{case}'.encode()).digest()[-8:],'big')
    g=draws(seed)
    def pick(options):
        n=len(options)
        while True:
            x=next(g)&((1<<(n-1).bit_length())-1)
            if x<n:return options[x]
    a=list(range(K))
    cls=np.repeat(range(4),inv.profiles[i]).tolist()
    z=np.full((1,9,136),-1,'h')
    for j,n in enumerate(lens):
        last=pick(a)
        for t in range(n):
            if t:
                if i:
                    block=cls[last]
                    if pick(range(20))>=13:block=pick([u for u in range(4) if u!=block])
                    last=pick([v for v in a if v!=last and cls[v]==block])
                else:last=pick([v for v in a if v!=last])
            if mask[j,t]:z[0,j,t]=last
    return inv.compute(z,1)[0]

def cycle_check(z,j,seed):
    # Directed edge list, rescoring the entire affected union at each step.
    bits=(1<<64)-1
    def draw():
        nonlocal seed
        seed=(seed+0x9e3779b97f4a7c15)&bits
        t=seed
        t=((t^(t>>30))*0xbf58476d1ce4e5b9)&bits
        t=((t^(t>>27))*0x94d049bb133111eb)&bits
        return t^(t>>31)
    def index(n):return (draw()>>32)*n>>32
    h=[v//21 for v in range(K)]
    for v in range(1,K):
        u=index(v+1)
        h[u],h[v]=h[v],h[u]
    edges=[]
    seen=set()
    for k,row in enumerate(z.tolist()):
        if k==j:continue
        seen.update(row)
        edges.extend((x,y) for x,y in zip(row,row[1:]) if min(x,y)>=0)
    inc=[{k for k,e in enumerate(edges) if v in e} for v in range(K)]
    saved=[]
    def count(es):
        return sum((h[edges[k][1]]-h[edges[k][0]])%4==1 for k in es)
    for t in range(1,16385):
        a,b=index(K),index(K-1)
        b+=b>=a
        u=((draw()>>11)+.5)/2**53
        affected=inc[a]|inc[b]
        old=count(affected)
        h[a],h[b]=h[b],h[a]
        if u>(.65*62/(.35*20))**(count(affected)-old):h[a],h[b]=h[b],h[a]
        if t>8192 and t%512==0:saved.append([v if k in seen else -1 for k,v in enumerate(h)])
    return saved

def main():
    start=time.monotonic()
    ref=np.load(TMP/'invariant-check.npz')['s']
    limit=sorted(ref,reverse=True)[int(.025*4096)-1]
    result=json.loads((OUT/'invariant.json').read_text())
    extreme=[]
    for i,row in enumerate(result['rows']):
        s=np.load(TMP/f'invariant-{i}.npz')['s']
        assert sum(x>max(0,limit+1e-12) for x in s)==row['hits']
        assert sum(x<=result['eye']+1e-12 for x in s)==row['low']
        case=int(np.argmin(s))
        value=remake(i,case)
        assert value==s[case]
        extreme.append([case,value])
    z=np.full((2,9,136),-1,'h')
    for k,x in enumerate([eye(),cycle.cycle_plant(0)]):
        for j,v in enumerate(x):z[k,j,:len(v)]=v
    z[:,~mask]=-1
    saved=np.empty((2,9,96,K),'h')
    raw=np.empty((2,9,3))
    cycle.lib.cycle(2,2,z,seeds,saved,raw)
    for k in range(2):
        for j in range(9):assert np.array_equal(cycle_check(z[k],j,int(seeds[j])),saved[k,j,:16])
    files=[f'{arm}-{i}' for arm in ['negative','positive','cv'] for i in range(24)]
    files+=['eye-0','fixed-0','cv-eye-0','cv-fixed-0']+[f'dist-{i}' for i in range(6)]
    files+=[f'invariant-{i}' for i in ['check',0,1,2,3]]
    bulk={}
    for f in files:
        p=TMP/(f+'.npz')
        bulk[p.name]=[p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()]
    out=dict(extreme=extreme,cycle_chains=18,seconds=time.monotonic()-start)
    print(out)
    (OUT/'verify.json').write_text(json.dumps(dict(**out,bulk=bulk))+'\n')

if __name__=='__main__':main()

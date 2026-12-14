"""Control and incremental ranges for the grouped placement implementation."""
import sys,random
from coupled import masks,locations,preimages,TARGETS,ref,R,G,P,subprocess,hashlib,json,collections
from positions import time
SALT=0x0e4bc7e0

def run(name,rows,control=False,bench=False):
    maps=list(masks())
    targets=TARGETS[10:20] if bench else TARGETS[:10]
    hashes=preimages(targets)
    text=' '.join(str(o+2*c) for o,c in zip(*maps))+'\n'
    text+=str(len(hashes))+'\n'+' '.join(map(str,sorted(hashes)))+'\n'
    text+=''.join('%s %s %s\n'%r for r in rows)
    file=G/(name+'.log')
    with file.open('w') as f:
        subprocess.run([G/'triples'],text=True,input=text,stdout=f,check=True)
    done=[];hits=[];placed=collections.defaultdict(dict)
    for line in file.read_text().splitlines():
        cmd,*vs=line.split()
        if cmd=='end':
            done.append([*map(int,vs[:-1]),float(vs[-1])]);continue
        w,x,y,a,b,g=map(int,vs)
        for t,m in enumerate((a,b)):
            if m>=0:
                assert m not in placed[w,t]
                placed[w,t][m]=(x,y)
        s=ref.seed_state(w,x,y)
        assert s==ref.seed_map(g)*pow(16807,1+w%4,P)%P
        if not control:
            for d in range(10):
                out=s*pow(16807,d,P)%P
                if out in targets:hits.append([targets.index(out),w,x,y,a,b,s,d])
    assert [tuple(r[:3]) for r in done]==rows
    for (w,t),pos in placed.items():
        loc=locations(w,maps[t])
        if control:assert pos==loc
        else: assert pos.items()<=loc.items()
    if control:
        assert sum(len(v) for v in placed.values())==sum(r[5] for r in done)
    totals=[sum(row[k] for row in done) for k in range(3,7)]
    worlds=sum(3*(hi-lo) if k==3 else hi-lo+1 for k,lo,hi in rows)
    result=dict(rows=done,hits=hits,totals=totals,worlds=worlds,absent=worlds*18-totals[2],
                hash=hashlib.sha256(file.read_bytes()).hexdigest(),bytes=file.stat().st_size)
    print(name,worlds,totals,len(hits),flush=True)
    (R/(name+'.json')).write_text(json.dumps(result,separators=(',',':'))+'\n')
    return result

def pilot():
    rng=random.Random(93815)
    pts=[0,1,P,P+1,2*P,2*P+1,SALT]+[n^SALT for n in [P,2*P,2*P+1]]
    rows=[(1,x,x) for x in pts]+[(3,k,k+1) for k in [1<<30,P-2,P-1]+[rng.randrange(1<<30,P) for _ in range(100)]]
    run('triple_controls',rows,control=True)
    r=run('triple_replay',[(1,0,2**20-1)])
    a=json.loads((R/'coupled_pilot.json').read_text())
    assert r['hits']==a['hits'] and r['totals'][:3]==a['totals'][:3]
    b=run('triple_speed',[(3,1<<30,(1<<30)+(1<<20))],bench=True)
    print('one CPU projected seconds',b['totals'][3]*1024)

def part(i,j):
    assert 0<=i<j<=128
    rows=[(3,(1<<30)+k*2**23,min(P,(1<<30)+(k+1)*2**23)) for k in range(i,j)]
    if j==128:
        rows.extend((1,n^SALT,n^SALT) for n in [P,2*P,2*P+1])
    run('part_%d_%d'%(i,j),rows)

if __name__=='__main__':
    if len(sys.argv)==1:pilot()
    else:part(*map(int,sys.argv[1:]))

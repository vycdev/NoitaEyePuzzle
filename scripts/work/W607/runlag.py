import itertools,json,subprocess,time
from pathlib import Path
from trial import src,rng,OUT
from audit import wire
D=Path('generated/work_W607')
def encode(Y):
    return [(x,y,z) for row in Y for x,y,z in zip(row,row[1:],row[2:])]
def packet(T,e,m):
    return ' '.join(map(str,[len(T),*e,m]+[r for t in T for r in t]))+'\n'
def run(q):
    return subprocess.check_output([D/'lag'],input=''.join(q),text=True).splitlines()
def plant(mode,i):
    g=rng('lag'+str(mode),i)
    labels=g.sample(range(83),83)
    f=[g.sample(range(4),4) if mode==2 else g.choices(range(4),k=(4 if mode else 83))
       for _ in range(83)]
    rows=[]
    for n in src.lens:
        row=[]
        state=g.randrange(4)
        for j in range(n):
            x=g.randrange(23)
            if x>=20:
                row.append(labels[x+60])
                state=g.randrange(4)
            else:
                r=labels[4*x+state]
                state=f[row[-1] if row else 66][state if mode else r]
                row.append(r)
        rows.append(row)
    return packet(encode(rows),labels[80:],mode)
def controls():
    q=[plant(m,i) for m in range(3) for i in range(1,25)]
    for m in range(3):
        q.append(packet([(0,1,r) for r in range(2,23)],(80,81,82),m))
    # Enumerate 2^6 phase strings for each small instance. The maximum
    # multiplicity of any valid coloring must dominate the forced component.
    floors=[]
    for m in range(3):
        for i in range(1,41):
            g=rng('tiny'+str(m),i)
            t=[tuple(g.sample(range(6),3)) for _ in range(10)]
            def valid(c):
                for (p,r,s),(a,b,d) in itertools.combinations(t,2):
                    if p!=a: continue
                    if (r==b if m==0 else c[r]==c[b]) and c[s]!=c[d]: return False
                    if m==2 and c[s]==c[d] and c[r]!=c[b]: return False
                return True
            floors.append(min(max(c.count(0),c.count(1)) for c in itertools.product(range(2),repeat=6) if valid(c)))
            q.append(packet(t,(80,81,82),m))
    v=list(map(int,run(q)))
    assert max(v[:72])<=20 and v[72:75]==[21]*3
    assert len(v)==len(q) and all(a<=b for a,b in zip(v[75:],floors))
    print('checks pass',flush=True)
if __name__=='__main__':
    tic=time.perf_counter()
    controls()
    Y=wire()[1]
    h=run([packet(encode(Y),(0,1,2),-1)])
    hist=[{i:v for i,v in enumerate(map(int,row.split())) if v} for row in h]
    assert len(hist)==3 and all(sum(k.values())==91881 for k in hist)
    print(hist,time.perf_counter()-tic)
    (OUT/'lag.json').write_text(json.dumps(hist))

from native import *
from fractions import Fraction
from math import lcm

def reduce(d):
    zs=[z for w in d['weights'] for z in w.values()]+d['penalty']
    def norm(z):return Fraction(z,d['scale']).limit_denominator(100)
    scale=lcm(*(norm(z).denominator for z in zs))
    if scale>10000:return d
    return dict(d,scale=scale,penalty=[int(norm(v)*scale) for v in d['penalty']],
                weights=[{u:int(norm(z)*scale) for u,z in w.items() if norm(z)>0} for w in d['weights']])

def weight(x,frame,i):
    best=18-i
    d=None
    for j in [i,*range(i-1,-1,-1)]:
        path=OUT/(frame+('_plus'+str(j) if j else '_strong')+'.json')
        if not path.exists():continue
        row=reduce(json.loads(path.read_text()))
        row['extra']=i
        a,b,c=exact_bound(x,row)
        if a/b>=best:
            best=a/b;d=row
            if j==i:break
    return d

def search(frame,i,r,rounds,budget,rep,guide=0,base='flex'):
    x=[s[int(frame=='payload'):] for s in inputs()]
    g,p=events(x)
    k=max(p)[0]+i
    d=None if (frame,i)==("payload",4) else weight(x,frame,i)
    qs,core,allowed=eligible(g)
    if d:
        total,cap,gains=exact_bound(x,d,True)
        slack=r*d['scale']-total+k*cap
        assert slack>=0
    else:
        cap=slack=0;gains={c:0 for c in schedules(g)}
    deficit=len(qs)*(r+i-18)
    start=seed(frame+'inter'+str(i),rep).getrandbits(31)
    anchors=[]
    if guide:
        fixed=json.loads((OUT/f'{frame}_{base}.json').read_text())['fixed']
        anchors=[sum(1<<int(v) for v,c in fixed.items() if c==a) for a in set(fixed.values())]
    rows=[]
    for dummy,C in [(0,gains),(1,[1<<v for v in g])]:
        for c in C:
            if not c:continue
            loss=(d['penalty'][next(bits(c))] if d else 0) if dummy else cap-gains[c]
            if loss>slack:continue
            miss=sum(not (c&q) for q in qs)
            if miss>deficit:continue
            bias=(40 if dummy else 20*(size(c)-1)) - miss//10 - (40*loss//slack if slack else 0)
            prefer=0
            if guide:
                if dummy:prefer=80 if not any(c&a for a in anchors) else -70
                else:prefer=100 if c in anchors else max(size(c&h)*25-size(c^h)*20 for h in anchors)
            rows.append((dummy,loss,miss,bias,prefer,c))
    data=f'{k} {len(rows)} {start} {rounds} {budget} {guide} {r} {slack} {deficit}\n'
    data+=encode(0)*2
    for a,b,c,e,f,m in rows:data+=f'{a} {b} {c} {e} {f} '+encode(m)+encode(0)*2
    for s in x:
        h,_=events([s])
        data+=encode(sum(1<<v for v in h))+''.join(encode(h[v]) for v in sorted(h))
    tic=time.perf_counter()
    p=subprocess.run([TMP/'extended'],input=data,text=True,check=True,capture_output=True)
    print(frame,i,r,len(rows),slack,p.stderr.strip(),round(time.perf_counter()-tic,2),flush=True)
    if not p.stdout:return
    plan,*slots=[list(map(int,line.split())) for line in p.stdout.splitlines()]
    fixed={v:j for j,h in enumerate(plan) for v in bits(rows[h][-1])}
    tables=[{str(v):a[v] for v in set(s)-set(fixed)} for s,a in zip(x,slots)]
    out=dict(fixed=fixed,tables=tables,r=83-len(fixed),extra=i,rep=rep,rounds=rounds,budget=budget,guide=guide,base=base)
    assert replay_tables(x,out)==r
    print('FOUND',frame,i,r,flush=True)
    (OUT/f'{frame}_at{i}.json').write_text(json.dumps(out)+'\n')

if __name__=='__main__':search(sys.argv[1],*map(int,sys.argv[2:8]),*sys.argv[8:])

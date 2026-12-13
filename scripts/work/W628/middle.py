from charged import *

def run(frame,i,r,rounds,budget,rep,guide=0,base='flex'):
    x=[s[int(frame=='payload'):] for s in inputs()]
    k,slack,deficit,l,u,rows=expand(x,frame,i,r)
    start=seed(frame+'middle'+str(i),rep).getrandbits(31)
    anchors=[]
    if guide:
        fixed=json.loads((OUT/(base+'.json')).read_text())['fixed']
        anchors=[sum(1<<int(v) for v,c in fixed.items() if c==a) for a in set(fixed.values())]
    data=f'{k} {len(rows)} {start} {rounds} {budget} {guide} {r} {slack} {deficit}\n'+encode(l)+encode(u)
    for dummy,loss,miss,c,a,b in rows:
        bias=(40 if dummy else 20*(size(c)-1)) - miss//10 - (40*loss//slack if slack else 0)
        prefer=0
        if guide:
            if dummy:prefer=80 if not any(c&h for h in anchors) else -70
            else:prefer=100 if c in anchors else max(size(c&h)*25-size(c^h)*20 for h in anchors)
        data+=f'{dummy} {loss} {miss} {bias} {prefer} '+encode(c)+encode(a)+encode(b)
    for s in x:
        h,_=events([s])
        data+=encode(sum(1<<v for v in h))+''.join(encode(h[v]) for v in sorted(h))
    tic=time.perf_counter()
    p=subprocess.run([TMP/'extended'],input=data,text=True,check=True,capture_output=True)
    print(frame,i,r,len(rows),slack,p.stderr.strip(),round(time.perf_counter()-tic,2),flush=True)
    if not p.stdout:return
    plan,*slots=[list(map(int,line.split())) for line in p.stdout.splitlines()]
    fixed={v:j for j,h in enumerate(plan) for v in bits(rows[h][3])}
    tables=[{str(v):a[v] for v in set(s)-set(fixed)} for s,a in zip(x,slots)]
    out=dict(fixed=fixed,tables=tables,r=83-len(fixed),extra=i,rep=rep,rounds=rounds,budget=budget,guide=guide,base=base)
    assert replay_tables(x,out)==r
    print('FOUND',frame,i,r,flush=True)
    (OUT/f'{frame}_at{i}.json').write_text(json.dumps(out)+'\n')

if __name__=='__main__':run(sys.argv[1],*map(int,sys.argv[2:8]),*sys.argv[8:])

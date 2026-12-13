from tight import *
from verify_flex import replay_tables
def encode(m):
    return str(size(m))+' '+' '.join(map(str,bits(m)))+'\n'
def run(frame,t,rounds,budget,rep,guidance=0):
    x=[s[t:] for s in inputs()]
    d=json.loads((OUT/(frame+'_strong.json')).read_text())
    k,needed,m,l,r,rows=tight(x,d)
    start=seed(frame+'cover',rep).getrandbits(31)
    data=f'{k} {len(rows)} {start} {rounds} {budget}\n'+encode(m)+encode(l)+encode(r)
    for row in rows:data+=''.join(map(encode,row))
    for s in x:
        g,_=events([s])
        data+=encode(sum(1<<v for v in g))+''.join(encode(g[v]) for v in sorted(g))
    if guidance:
        fixed=json.loads((OUT/'body_flex.json').read_text())['fixed']
        anchors=[sum(1<<int(v) for v,c in fixed.items() if c==i) for i in range(28)]
        def prefer(c):
            return 10 if c in anchors else max(size(c&h)*2-size(c^h) for h in anchors)
        data+=str(guidance)+' '+' '.join(str(prefer(c)) for c,u,v in rows)+'\n'
    tic=time.perf_counter()
    p=subprocess.run([TMP/'cover'],input=data,text=True,check=True,capture_output=True)
    print(frame,p.stderr,time.perf_counter()-tic,flush=True)
    if not p.stdout:return
    plan,*slots=[list(map(int,line.split())) for line in p.stdout.splitlines()]
    fixed={v:j for j,h in enumerate(plan) for v in bits(rows[h][0])}
    tables=[{str(v):a[v] for v in set(s)-set(fixed)} for s,a in zip(x,slots)]
    out=dict(fixed=fixed,tables=tables,r=83-len(fixed),plan=plan,guidance=guidance,rep=rep,rounds=rounds,budget=budget)
    assert replay_tables(x,out)==83-needed
    print('OPTIMUM',out['r'],flush=True)
    (OUT/f'{frame}_flex.json').write_text(json.dumps(out)+'\n')

if __name__=='__main__':run(sys.argv[1],int(sys.argv[1]=='payload'),*map(int,sys.argv[2:]))

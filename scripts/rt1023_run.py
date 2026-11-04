from rt1023_common import *

def parse_old(p):
    tokens=Path(p).read_text().split();it=iter(tokens)
    n,a,m=int(next(it)),int(next(it)),int(next(it));cap=float(next(it));limit=int(next(it));en=int(next(it))
    arm,seed,tracing=[int(next(it)) for _ in range(3)]
    domains=[[int(next(it)) for _ in range(int(next(it)))] for j in range(4)]
    q=[int(next(it)) for _ in range(n)];ct=[];cr=[]
    for j in range(m):
        ll,kk=int(next(it)),int(next(it));ct.append([int(next(it)) for _ in range(ll)]);cr.append([int(next(it)) for _ in range(kk)])
    return {'n':n,'a':a,'ct':ct,'cr':cr,'q':q,'domains':domains,'old_arm':arm,'old_seed':seed,'trailer':list(it)}

def serialize(d,cap=300,limit=1,enum=False,mode=0):
    n=d.get('n',83);a=d['a'];dom=d.get('domains',[list(range(a)),list(range(a)),[0],[0]])
    z=[n,a,len(d['ct']),cap,limit,int(enum),mode,n,len(dom[0]),*dom[0],len(dom[1]),*dom[1],*d.get('q',[-1]*n)]
    for ct,cr in zip(d['ct'],d['cr']):z.extend([len(ct),len(cr),*ct,*cr])
    return ' '.join(map(str,z))+'\n'

def run(name,d,cap=300,limit=1,enum=False,mode=0):
    inp=GEN/'inputs'/f'{name}.in';out=GEN/'outputs'/f'{name}.jsonl'
    assert not out.exists(),f'No overwrite of sealed output {name}'
    inp.write_text(serialize(d,cap,limit,enum,mode))
    model=str(LMROOT/f"generated/models/A{d['a']}_order5.bin") if d['a'] in [27,30] and not mode else '-'
    start=time.monotonic()
    with inp.open() as f,out.open('w') as o:
        p=subprocess.run([str(GEN/'engine'),model],stdin=f,stdout=o,stderr=subprocess.PIPE,timeout=cap+30,env=os.environ)
    if p.returncode:raise RuntimeError((p.returncode,p.stderr.decode()))
    rows=[json.loads(l) for l in out.read_text().splitlines()]
    rec={'name':name,'input':pin(inp),'output':pin(out),'wall_seconds':time.monotonic()-start,**rows[-1]}
    with (GEN/'CALLS1023.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
    write(GEN/f'SEAL_{name}.json',rec)
    return rows,rec

if __name__=='__main__':
    subprocess.run(['clang++','-std=c++17','-O3','scripts/rt1023_engine.cpp','-o',str(GEN/'engine')],cwd=ROOT,check=True)
    write(OUT/'BUILD1023.json',{'source':pin(ROOT/'scripts/rt1023_engine.cpp'),'binary':pin(GEN/'engine'),'command':'clang++ -std=c++17 -O3 scripts/rt1023_engine.cpp -o results/redteam_hybrid_1023_20261104/generated/engine','independent':True})

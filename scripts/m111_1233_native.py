"""Task-local native decoder adapter; solver packets exclude planted answers."""
from m111_1233_round3_models import *
def compile_engine():
    setup();disk('compile');subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/m111_1233_solver.cpp'),'-o',str(G/'solver')],check=True,env=os.environ.copy())
    return pin(G/'solver')
def export(d,ct,path,cap=900,supplied=None,latent=None,level='R'):
    if level=='R':
        ds=DSU();_,forks=geometry()
        for(a,b),f in forks.items():
            for t in range(f):ds.join((a,t),(b,t))
        for t,e in enumerate(MASK):
            if e:ds.join((0,t),(1,t))
        owner={(b,t):ds.find((b,t))for b,n in enumerate(L)for t in range(n)};fixed={};neq=[]
    else:
        owner,fixed,neq,issues=grammar(d['bridge'],True);assert not issues
    roots=sorted(set(owner.values()));ids={c:i for i,c in enumerate(roots)};initial=[-1]*len(roots)
    for c,v in fixed.items():initial[ids[c]]=v
    if latent is not None:
        for b,n in enumerate(L):
            for t in range(n):
                j=ids[owner[b,t]]
                if initial[j]>=0:assert initial[j]==latent[b][t]
                initial[j]=latent[b][t]
    k,sig=supplied if supplied is not None else(-1,[-1]*83);nums=[1233,*L,len(roots),16,cap,int(supplied is not None),k,0,*sig,*initial,len(neq)]
    nums.extend(x for a,b in neq for x in (ids[a],ids[b]));nums.extend(ids[owner[b,t]]for b,n in enumerate(L)for t in range(n));nums.extend(sum(ct,[]))
    for key in range(16):
        for site,perm,_ in action3(d['extra'],key,d['bridge'].startswith('TRIPLE')):nums.extend([site,*perm])
    path.write_text(' '.join(map(str,nums))+'\n');return dict(owner=owner,roots=roots,ids=ids)
def solve(d,ct,label,cap=900,supplied=None,latent=None,level='R'):
    disk('native_launch:'+label);clock('native_launch:'+label);work=G/'solver_runs'/label;work.mkdir(parents=True,exist_ok=True);inp=work/'input.txt';out=work/'output.txt';schema=export(d,ct,inp,cap,supplied,latent,level);tick=time.monotonic()
    with (G/'outputs'/(label+'.stderr')).open('w')as err:
        child=subprocess.Popen([str(G/'solver'),str(inp),str(out)],cwd=work,stderr=err,stdout=subprocess.DEVNULL,env=os.environ.copy());event('CHILDREN1233',dict(utc=utc(),action='launch',pid=child.pid,label=label,solver_cwd=str(work.relative_to(ROOT)),answer_files_exported=0))
        try:
            while True:
                try:code=child.wait(timeout=30);break
                except subprocess.TimeoutExpired:
                    disk('native_running:'+label,False);clock('native_running:'+label)
                    if time.monotonic()-tick>cap+15:child.terminate();code=child.wait(timeout=5);break
        finally:
            if child.poll()is None:child.kill();child.wait()
            event('CHILDREN1233',dict(utc=utc(),action='reaped',pid=child.pid,label=label,code=child.returncode,seconds=time.monotonic()-tick))
    assert code==0,(label,code);ss=out.read_text().split();status=ss[0];rr=dict(status=status,nodes=int(ss[1]),leaves=int(ss[2]),native_seconds=float(ss[3]),seconds=time.monotonic()-tick,input=pin(inp),output=pin(out))
    if status=='SAT':
        key=int(ss[4]);sig=list(map(int,ss[5:88]));vals=list(map(int,ss[88:]));assert len(vals)==len(schema['roots']);z=[[vals[schema['ids'][schema['owner'][b,t]]]for t in range(n)]for b,n in enumerate(L)];p=transform3(d,key,z)
        assert sorted(sig)==list(range(83));assert replay3(d,key,sig,p)==ct
        rr.update(key=key,sigma=sig,latent=z,plaintext=p,exact_reencryption=True)
    return rr
def controls():
    setup();clock('native_controls');compile_engine();rows=[]
    for d in designs3():
        for j in range(2):
            # Already frozen admission plants; engineering replay, not fresh gates.
            p=read(G/'answers'/(d['name']+'_'+str(j)+'.json'));ct=read(G/'inputs'/(d['name']+'_'+str(j)+'.json'))['ciphertext']
            r=solve(d,ct,'known_'+str(d['index'])+'_'+str(j),30,(p['key'],p['sigma']));assert r['status']=='SAT'and r['plaintext']==p['plaintext']
            fault=[x.copy()for x in ct];fault[0][0]=(fault[0][0]+1)%83;f=solve(d,fault,'knownfault_'+str(d['index'])+'_'+str(j),30,(p['key'],p['sigma']));assert f['status']=='UNSAT'
            rows.append(dict(name=d['name'],case=j,characters=1027,exact=True,valid=True,fault='UNSAT',nodes=r['nodes']))
    dump('NATIVE_CONTROLS1233',dict(utc=utc(),rows=rows,characters=1027*len(rows),fresh_gate_credit=0,engine=pin(G/'solver'),code=[pin(ROOT/'scripts/m111_1233_solver.cpp'),pin(Path(__file__))]));checkpoint('main native decoder supplied-key replay and fault controls')
if __name__=='__main__':globals()[sys.argv[1]]()

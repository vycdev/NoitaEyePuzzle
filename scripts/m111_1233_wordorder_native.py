"""Two single-thread native workers; answers are never serialized to them."""
from m111_1233_wordorder_models import *
late_source=word_source
bridge_transform=render
bridge_replay=late_replay
def compile_engine():
    setup();disk('bridge_compile');subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/m111_1233_wordorder_solver.cpp'),'-o',str(G/'wordorder_solver')],check=True,env=os.environ.copy());return pin(G/'wordorder_solver')
def legal_classes():
    owner,fixed,neq,issues=late_grammar(True);assert not issues
    roots=sorted(set(owner.values()));return owner,{x:i for i,x in enumerate(roots)}
def export(d,ct,path,cap,supplied=None):
    owner,ids=legal_classes();_,fixed,neq,issues=late_grammar(True);assert not issues;sig=supplied if supplied is not None else[-1]*83;initial=[-1]*len(ids)
    for cl in fixed:initial[ids[cl]]=-2
    neq=list(neq)+[(owner[a],owner[b])for cells in TRIPLE_CELLS for a,b in itertools.combinations(cells,2)]
    nums=[1233,*L,len(ids),1,cap,int(supplied is not None),0,0,*sig,*initial,len(neq)]
    nums.extend(x for a,b in neq for x in(ids[a],ids[b]));nums.extend(ids[owner[b,t]]for b,n in enumerate(L)for t in range(n));nums.extend(sum(ct,[]))
    for site,p,_ in bridge_actions(d['law']):nums.extend([site,*p])
    path.write_text(' '.join(map(str,nums))+'\n');return owner,ids
def source_legal(d,z):
    owner,fixed,neq,issues=late_grammar(True);assert not issues;values={}
    for b,n in enumerate(L):
        for t in range(n):
            cl=owner[b,t]
            if cl in values and values[cl]!=z[b][t]:return False
            values[cl]=z[b][t]
    if any(values[a]==values[b]for a,b in neq):return False
    if any(sorted(z[b][t]for b,t in cells)!=[23,24,25]for cells in TRIPLE_CELLS):return False
    for cl in source_classes(False):
        if len({z[b][t]for b,t in cl})!=1:return False
    if z[5][54]!=z[7][58]:return False
    aa=bridge_actions(d['law']);products=[]
    for b,end in((5,54),(7,58)):
        h=list(range(83))
        for a in z[b][:end]:h=[h[aa[a][1][x]]for x in range(83)]
        products.append(h)
    return products[0]==products[1]
def parse(d,ct,inp,out,schema):
    ss=out.read_text().split();r=dict(status=ss[0],nodes=int(ss[1]),leaves=int(ss[2]),native_seconds=float(ss[3]),max_depth=int(ss[4]),input=pin(inp),output=pin(out))
    if r['status']=='SAT':
        key=int(ss[5]);assert key==0;sig=list(map(int,ss[6:89]));vs=list(map(int,ss[89:]));owner,ids=schema;assert len(vs)==len(ids);z=[[vs[ids[owner[b,t]]]for t in range(n)]for b,n in enumerate(L)];p=bridge_transform(d,z);assert source_legal(d,z)and bridge_replay(d,0,sig,p)==ct
        r.update(key=0,sigma=sig,latent=z,plaintext=p,source_legal=True,exact_reencryption=True)
    return r
def batch(entries,cap):
    """entries contain ct/model/label and optional supplied sigma, never p."""
    assert len(entries)<=2;setup();disk('bridge_batch_launch');clock('bridge_batch_launch');active=[];started=[];results=[None]*len(entries)
    try:
        for i,e in enumerate(entries):
            work=G/'solver_runs'/e['label'];work.mkdir(parents=True,exist_ok=True);inp=work/'input.txt';out=work/'output.txt';schema=export(e['model'],e['ct'],inp,cap,e.get('sigma'));err=(work/'stderr.txt').open('w');p=subprocess.Popen([str(G/'wordorder_solver'),str(inp),str(out),str(G/'lm27.npy')],cwd=work,stdout=subprocess.DEVNULL,stderr=err,env=os.environ.copy());r=dict(i=i,process=p,err=err,input=inp,output=out,schema=schema,entry=e,start=time.monotonic());active.append(r);started.append(r);event('CHILDREN1233',dict(utc=utc(),action='launch',pid=p.pid,label=e['label'],workers=len(active),answer_files_exported=0))
        while active:
            try:active[0]['process'].wait(timeout=15)
            except subprocess.TimeoutExpired:pass
            now=time.monotonic();disk('bridge_batch_running',False);clock('bridge_batch_running')
            for r in active[:]:
                p=r['process']
                if p.poll()is None and now-r['start']>cap+20:p.terminate();p.wait(timeout=5)
                if p.poll()is not None:
                    event('CHILDREN1233',dict(utc=utc(),action='reaped',pid=p.pid,label=r['entry']['label'],code=p.returncode,seconds=now-r['start']));assert p.returncode==0,(r['entry']['label'],p.returncode);r['err'].close();active.remove(r)
        for r in started:results[r['i']]=parse(r['entry']['model'],r['entry']['ct'],r['input'],r['output'],r['schema'])
    finally:
        for r in active:
            p=r['process']
            if p.poll()is None:p.kill()
            p.wait();r['err'].close();event('CHILDREN1233',dict(utc=utc(),action='reaped',pid=p.pid,label=r['entry']['label'],code=p.returncode,reason='OWNED_FINALLY_CLEANUP'))
    return results

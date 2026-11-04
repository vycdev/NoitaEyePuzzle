"""One native puzzle consumer per immutable call, with exact output seals."""
from wm1021_common import *
from wm1021_designs import permutation,cipher_to_emission

def call(tag,consumer,ct,crib,A,N=83,cap=60,domains=None,fixed=None,mode=0,limit=1,
         table=None,e=0,orth=False,spec=None,baseline=False,arm=None):
    guard(cap)
    ds=domains or [list(range(A)),list(range(A)),[0],[0]]
    q=[-1]*N if fixed is None else fixed
    binary=('baseline_'if baseline else'')+('whole'if consumer=='WHOLE'else'language'if consumer in ['LDS','ANNEAL']else consumer)
    if consumer=='gated'and baseline:binary='baseline_tolerant'
    if consumer in ['tolerant','gated']:args=[N,A,len(ct),A,cap,limit,mode,0,-1,e,int(orth)]
    elif consumer=='relation':args=[N,A,len(ct),A,cap,limit,mode,0,-1,28 if len(ct)==9 else -1]
    else:args=[N,A,len(ct),cap,limit,mode,(1 if consumer=='LDS'else 4 if consumer=='WHOLE'else 2)if arm is None else arm,1021030000+sum(map(ord,tag)),0]
    for d in ds:args +=[len(d),*d]
    args+=q
    for b,c in zip(ct,crib):args +=[len(b),len(c),*b,*c]
    ip=G/'inputs'/(tag+'.in');op=G/'outputs'/(tag+'.jsonl')
    encoded=' '.join(map(str,args))+'\n'
    if ip.exists()or op.exists():
        existing=[json.loads(s)for s in(G/'calls1021.jsonl').read_text().splitlines()if json.loads(s)['tag']==tag]
        assert len(existing)==1 and ip.read_text()==encoded and existing[0]['input_sha256']==sha(ip)and existing[0]['output_sha256']==sha(op),('RESUME_CHANGED_OR_INCOMPLETE',tag)
        raw=[json.loads(s)for s in op.read_text().splitlines()]
        return dict(existing[0],reused_after_queue_restart=True),[h for h in raw[:-1]if'q'in h]
    ip.write_text(encoded)
    cmd=[str(G/binary),str(table or G/f'tables/A{A}.actions')]
    if consumer in ['LDS','ANNEAL','WHOLE']:
        lm=read(R/'PINS1021.json')['pins'].get(f'LM_A{A}')
        cmd +=[lm['path']if lm else'-']
        if not baseline:
            mp=G/'inputs'/(tag+'.map')
            rows=[permutation(len(b),spec)if spec else list(range(len(b)))for b in ct]
            mp.write_text(' '.join(str(v)for b in rows for v in b+[-1]*(150-len(b)))+'\n')
            cmd+=['-',str(mp)]
    began=time.monotonic()
    with ip.open()as fi,op.open('w')as fo:
        p=subprocess.run(cmd,stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=cap+20)
    if p.returncode:raise RuntimeError((tag,p.returncode,p.stderr))
    raw=[json.loads(s)for s in op.read_text().splitlines()];summary=raw[-1]
    hits=[h for h in raw[:-1]if'q'in h]
    summary.update(tag=tag,consumer=consumer,A=A,N=N,baseline=baseline,cap=cap,
        wall_seconds=time.monotonic()-began,input_sha256=sha(ip),output_sha256=sha(op),
        witnesses=len(hits),command=cmd)
    append(G/'calls1021.jsonl',summary)
    if summary['wall_seconds']>2:print(tag,summary['status'],len(hits),round(summary['wall_seconds'],3),flush=True)
    return summary,hits

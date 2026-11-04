"""Serial native role calls; immutable per-call packets and output hashes."""
from fs1020_common import *

def call(tag,A,ct,crib,c0,role,kind='tolerant',e=1,orth=True,cap=60,domains=None,fixed=None,N=83,table=None,mode=0,arm=1,limit=10000,model=True):
    timing=checkpoint('before_call',tag=tag,cap_seconds=cap)
    assert timing['awake_seconds']+cap+1200<12000,'20-minute closeout reserve'
    if role=='CT':ct=[[c]+row for c,row in zip(c0,ct)];crib=[[-1]+row for row in crib]
    domains=domains or [list(range(A)),list(range(A)),[0],[0]]
    fixed=fixed if fixed is not None else [-1]*N
    if kind in ['tolerant','baseline']:args=[N,A,len(ct),A,cap,limit,mode,0,-1,e,int(orth)]
    else:args=[N,A,len(ct),cap,limit,mode,arm,1020100000+int(tag[-2:])if tag[-2:].isdigit()else 1020100000,0]
    for ds in domains:args += [len(ds),*ds]
    args+=fixed
    for row,cr in zip(ct,crib):args +=[len(row),len(cr),*row,*cr]
    ip=G/'inputs'/(tag+'.in');op=G/'outputs'/(tag+'.jsonl');mp=G/'inputs'/(tag+'.c0')
    encoded=' '.join(map(str,args))+'\n'
    metadata=' '.join(map(str,c0+[0]*(9-len(c0))))+'\n'
    if ip.exists():
        assert ip.read_text()==encoded and mp.read_text()==metadata,('RESUME_INPUT_CHANGED',tag)
        if op.exists()and op.stat().st_size:
            old=[json.loads(x)for x in op.read_text().splitlines()]
            existing=[json.loads(x)for x in (G/'calls.jsonl').read_text().splitlines()if json.loads(x)['tag']==tag]
            assert existing and existing[-1]['output_sha256']==sha(op)
            return existing[-1],[h for h in old if 'q'in h and h.get('type')!='summary']
        write(G/'inputs'/(tag+'.startup.json'),dict(tag=tag,reason='Baseline executable mode was not preserved by copyfile; launch rejected before any native child existed.',input_sha256=sha(ip),old_output_bytes=op.stat().st_size if op.exists()else None))
    else:
        ip.write_text(encoded);mp.write_text(metadata)
    table=table or G/f'tables/{A}_M61_A4.actions'
    cmd=[str(G/kind),str(table)]
    if kind=='language':
        lp=LANE3/f'results/language_naming_1013_20261104/generated/models/A{A}_order5.bin'
        cmd +=[str(lp)if model else'-']
    if kind!='baseline':cmd +=[str(int(role=='KEY')),str(mp)]
    began=time.monotonic()
    with ip.open()as fi,op.open('w')as fo:subprocess.run(cmd,stdin=fi,stdout=fo,check=True,timeout=cap+20)
    raw=[json.loads(s)for s in op.read_text().splitlines()]
    summary=raw[-1];hits=[h for h in raw if ('q'in h and h.get('type')!='summary')]
    summary.update(tag=tag,A=A,role=role,kind=kind,input_sha256=sha(ip),output_sha256=sha(op),cap=cap,wall_seconds=time.monotonic()-began,hits1020=len(hits))
    with (G/'calls.jsonl').open('a')as f:f.write(canon(summary)+'\n')
    if summary['wall_seconds']>2:print(tag,summary.get('status'),len(hits),round(summary['wall_seconds'],3),flush=True)
    return summary,hits

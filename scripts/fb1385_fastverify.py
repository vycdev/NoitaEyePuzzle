"""Bounded independent batched push-position replay for all retained puzzle keys."""
from fb1385_run import *
beg=awake();spec=read(sys.argv[2]);checked=messages=characters=0

def process(rows,p,allowed):
    global checked,messages,characters
    if not rows:return
    assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=3*1024**3
    auditbatch([r['witness'] for r in rows],p,allowed)
    keys=[r['witness'] for r in rows];B=len(keys);n=p['n'];idx=np.arange(B)
    T=np.array([k['T'] for k in keys]);q=np.array([k['q'] for k in keys]);pushes=np.argsort((T+1)%n,axis=2)
    rs=np.array(p['readers']);scores=np.zeros(B);num=0
    if p['S_path'] not in _local_tables:_local_tables[p['S_path']]=np.fromfile(p['S_path'],dtype=np.float64)
    tab=_local_tables[p['S_path']]
    for b,(ct,crib) in enumerate(zip(p['ciphertext'],p['crib'])):
        text=np.array([k['plaintext'][b] for k in keys]);pos=np.argsort(q,axis=1);rolling=np.zeros(B,dtype=np.int64)
        for t,y in enumerate(ct):
            x=text[:,t];emitted=np.argmax(pos==rs[x,None],axis=1);assert np.all(emitted==y)
            pos=np.take_along_axis(pushes[idx,x,:],pos,axis=1)
            order=min(5,t+1);rolling=(rolling%(27**4))*27+x
            if crib[t] is None:
                scores+=tab[sum(27**i for i in range(1,order))+rolling];num+=1
    scores/=max(1,num)
    assert np.all(np.abs(scores-np.array([k['S_unknown_mean'] for k in keys]))<1e-9)
    checked+=B;messages+=B*len(p['ciphertext']);characters+=B*sum(map(len,p['ciphertext']))

_local_tables={}
for c in spec['runs']:
    p=parse_input(c['source']);allowed=[set(b) for b in bankread(c['bank'])] if c.get('bank') else None;rows=[]
    with gzip.open(c['stream'],'rt') as f:
        for line in f:
            rows.append(json.loads(line))
            if len(rows)==256:process(rows,p,allowed);rows=[]
    process(rows,p,allowed)
write(Path(sys.argv[1]),dict(status='PASS',elapsed_seconds=awake()-beg,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,witnesses=checked,messages=messages,characters=characters,legal_keys=True,all_nine_exact_reencrypt=True,S_recount=True,independent='Inverse push-position replay plus independently batched pull-deck/legal-bank/prefix check; exact S accumulation, no truth input'))

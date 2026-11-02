"""Step 867: task-local clocks, source/key framing and serialization."""
import os
for _n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
           'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[_n]='1'
import datetime, hashlib, json, math, pathlib, random, time
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]; G=D/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=datetime.datetime.fromisoformat('2026-11-02T00:05:54+00:00')
L=[98,102,117,101,136,123,118,119,113]
OFF=[0,98,200,317,418,554,677,795,914]
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text())
def write(p,x):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def filepin(p):
    p=pathlib.Path(p)
    return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc)
    x=dict(stage=stage,utc=now.isoformat(),awake_s=(now-START).total_seconds(),own_cpu_s=time.process_time(),**kw)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canonical(x)+'\n')
    print(canonical(x),flush=True)
    assert x['awake_s']<14400, 'Four-hour task limit'
    return x
def checkpoint(stage,**kw):write(D/(stage.upper()+'_CHECKPOINT.json'),clock(stage,**kw))
def matchings(m):return math.comb(m,6)*15
def bits(N=83,A=27):
    bank=N*math.comb(N-A,A)/(N-A)
    action=math.log2(matchings(min(14,A))*matchings(min(13,N-A)))
    deck=math.lgamma(N+1)/math.log(2)
    return dict(N=N,A=A,action_per_letter=action,actions=A*action,labels=deck,
                bank=math.log2(bank),origin=math.log2(A),
                raw_output_upper=1027*math.log2(N),plaintext_raw=1027*math.log2(A),
                R0=0,R1=A*action,R2=A*action,R3=A*action+deck,R4=A*action+deck,
                R5=A*action+deck+math.log2(bank)+math.log2(A))
def build_key(seed,N=83,A=27):
    # Same independent-bank and matching law as rebuild788; new seeds only.
    r=random.Random(seed)
    cuts=[0]+sorted(r.sample(range(1,N-A),A-1))+[N-A]
    gaps=[cuts[j+1]-cuts[j] for j in range(A)]
    readsites=[r.randrange(N)]
    for gap in gaps[:-1]:readsites.append((readsites[-1]+gap+1)%N)
    X=sorted(readsites)[:min(14,A)]
    Y=[x for x in range(N) if x not in readsites][:min(13,N-A)]
    deck=list(range(N));r.shuffle(deck)
    tapes=[];actions=[]
    for a in range(A):
        pairs=[]
        for pool in (X,Y):
            q=r.sample(pool,6);pairs += [q[i:i+2] for i in (0,2,4)]
        T=list(range(N))
        for x,y in pairs:T[x],T[y]=T[y],T[x]
        tapes.append(pairs);actions.append([(T[p]+1)%N for p in range(N)])
    return dict(N=N,A=A,S=[(p+1)%N for p in range(N)],read=readsites,D=deck,
                X=X,Y=Y,swaps=tapes,U=actions,delay=3)

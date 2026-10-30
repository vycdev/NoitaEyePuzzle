"""Step600 synthetic-only fixed effort particle engine, one numerical thread."""
import os
for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_name]='1'
import datetime, hashlib, json, math, re, time
from pathlib import Path
import numpy as np

P=Path(__file__).resolve().parent
G=P/'generated'
DATA=Path('/Users/vycdev/code/NoitaEyePuzzle')
START=json.loads((P/'START.json').read_text())
try:os.nice(10)
except OSError:pass

def plain(x):
    if isinstance(x,dict):return {str(k):plain(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [plain(v) for v in x]
    if isinstance(x,np.ndarray):return plain(x.tolist())
    if isinstance(x,np.generic):return plain(x.item())
    if isinstance(x,float) and not math.isfinite(x):return None
    return x
def canonical(x):return json.dumps(plain(x),sort_keys=True,separators=(',',':'),allow_nan=False)
def save(path,x):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(plain(x),sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,**extra):
    elapsed=time.time()-START['epoch']
    if elapsed>START['cap_seconds']-60:raise TimeoutError('four-hour total cap reserve')
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_s=elapsed,remaining_s=14400-elapsed,**extra)
    with (P/'CLOCK.jsonl').open('a') as f:f.write(canonical(row)+'\n')
    print(canonical(row),flush=True)
    return row
def rng(*tags):
    h=hashlib.sha256(canonical([612000000,*tags]).encode()).digest()
    return np.random.Generator(np.random.PCG64(int.from_bytes(h[:16],'little')))
def normalize(raw,lang):
    s=raw.decode('utf-8-sig')
    a=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
    if a:s=s[a.end():]
    b=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
    if b:s=s[:b.start()]
    return re.sub('[^A-Z]+' if lang=='en' else '[^A-ZÄÖÅ]+',' ',s.upper()).strip()

class Book:
    def __init__(self,meta):
        self.meta=meta;raw=(DATA/meta['path']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=meta['sha256']:raise ValueError('book pin '+meta['path'])
        self.alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ '+('' if meta['language']=='en' else '')
        if meta['language']=='fi':self.alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
        text=normalize(raw,meta['language']);code={c:i for i,c in enumerate(self.alphabet)}
        self.text=np.fromiter((code[c] for c in text),dtype=np.uint8,count=len(text));self.A=len(code)
        self.cdfs=[]
        a=self.text.astype(np.int64);A=self.A
        for order in range(4):
            counts=np.zeros((A**order,A),dtype=np.uint32)
            ctx=np.zeros(len(a)-order,dtype=np.int64)
            for j in range(order):ctx=ctx*A+a[j:len(a)-order+j]
            np.add.at(counts,(ctx,a[order:]),1)
            if order:
                empty=counts.sum(1)==0
                # Backoff only for unseen contexts, retaining original empirical counts.
                lower=np.diff(self.cdfs[order-1],axis=1,prepend=np.zeros((A**(order-1),1),dtype=np.uint32))
                counts[empty]=lower[np.flatnonzero(empty)%(A**(order-1))]
            self.cdfs.append(np.cumsum(counts,axis=1,dtype=np.uint32))
    def opening(self,seed):
        r=rng('opening',seed,self.meta['book']);at=int(r.integers(len(self.text)-100))
        return self.text[at:at+24].copy(),at
    def draw(self,ctx,r,exclude=None):
        ctx=np.asarray(ctx,dtype=np.int64);n=len(ctx);A=self.A
        order=np.full(n,3,dtype=np.int8);c=ctx.copy()
        if exclude is None:
            cf=self.cdfs[3];total=cf[c,-1].astype(np.int64);u=(r.random(n)*total).astype(np.int64)
        else:
            exclude=np.asarray(exclude,dtype=np.int64)
            while True:
                total=np.empty(n,dtype=np.int64);before=np.empty(n,dtype=np.int64);mass=np.empty(n,dtype=np.int64)
                for o in range(4):
                    ix=np.flatnonzero(order==o)
                    if not len(ix):continue
                    cf=self.cdfs[o];total[ix]=cf[c[ix],-1]
                    before[ix]=np.where(exclude[ix]>0,cf[c[ix],np.maximum(exclude[ix]-1,0)],0)
                    mass[ix]=cf[c[ix],exclude[ix]].astype(np.int64)-before[ix]
                bad=total==mass
                if not bad.any():break
                if np.any(order[bad]==0):raise ValueError('no unequal token in book')
                order[bad]-=1;c[bad]%=np.power(A,order[bad].astype(np.int64))
            u=(r.random(n)*(total-mass)).astype(np.int64)
            u+=np.where(u>=before,mass,0)
        lo=np.zeros(n,dtype=np.int64);hi=np.full(n,A,dtype=np.int64)
        for _ in range(math.ceil(math.log2(A))+1):
            mid=(lo+hi)//2;v=np.empty(n,dtype=np.int64)
            for o in range(4):
                ix=np.flatnonzero(order==o)
                if len(ix):v[ix]=self.cdfs[o][c[ix],np.minimum(mid[ix],A-1)]
            greater=v<=u
            lo=np.where(greater,mid+1,lo);hi=np.where(greater,hi,mid)
        if np.any(lo>=A):raise ValueError('inverse CDF')
        return lo.astype(np.uint8)
    def context(self,opening):
        a=opening[-3:];return int(a[0])*self.A*self.A+int(a[1])*self.A+int(a[2])

def books():return [Book(m) for m in json.loads((P/'BOOKS.json').read_text())]

def make_core(seed,A):
    """Same declared TC109/CORE8 law; fresh independent600 namespace draws."""
    r=rng('core',seed,A);N=83;ids=np.arange(N,dtype=np.uint8)
    read=r.choice(N,A,replace=False).astype(np.uint8)
    outside=np.array([x for x in range(N) if x not in read],dtype=np.uint8)
    F=np.concatenate((read,r.permutation(outside)[:41-A]));Fset=set(F.tolist())
    other=np.array([x for x in range(N) if x not in Fset],dtype=np.uint8)
    favorites=r.permutation(ids)[:41];rest=np.array([x for x in range(N) if x not in favorites],dtype=np.uint8)
    deck=ids.copy();deck[r.permutation(F)]=favorites;deck[r.permutation(other)]=rest
    S=ids.copy();S[F]=r.permutation(F);S[other]=r.permutation(other)
    xf=r.permutation(F);xn=r.permutation(other)
    for i in range(41):
        if r.random()<.015673386:S[xf[i]],S[xn[i]]=S[xn[i]],S[xf[i]]
    actions=[];pairs=[];attempts=[]
    for a in range(A):
        for attempt in range(1,100001):
            T=ids.copy();ps=[]
            for j in range(8):
                x=int(r.integers(N));cross=r.random()<.015673386
                pool=(other if cross else F) if x in Fset else (F if cross else other)
                ys=pool[pool!=x];y=int(ys[int(r.integers(len(ys)))])
                T[x],T[y]=T[y],T[x];ps.append([x,y])
            U=S[T]
            if not np.any(U[read]==read[a]):break
        else:raise ValueError('CORE8 rejection cap')
        actions.append(U);pairs.append(ps);attempts.append(attempt)
    return dict(deck=deck,read=read,S=S,actions=np.array(actions,dtype=np.uint8),core_pairs=pairs,core_attempts=attempts,regionF=F,regionN=other)

def family(core,name):
    k={**core,'id':name,'kind':'K0' if name in ('K0','CG8') else 'LF4' if name.startswith('LF4') else 'QT',
       'd':3 if name.startswith('QT') else 0,'guard':True,'spare':next(x for x in range(len(core['deck'])) if x not in core['read'])}
    if name in ('LF4-TC6','QT_TC6_3'):
        acts=[]
        for ps in core['core_pairs']:
            T=np.arange(len(core['deck']),dtype=np.uint8)
            for x,y in ps[:6]:T[x],T[y]=T[y],T[x]
            acts.append(core['S'][T])
        k['actions']=np.array(acts,dtype=np.uint8)
    if name=='CG8':k['actions']=np.array([u if a%4==3 else core['S'] for a,u in enumerate(core['actions'])],dtype=np.uint8)
    return k

def initial(k,n):
    return {'D':np.tile(k['deck'],(n,1)), 'hist':np.zeros((n,3),dtype=np.int16),
            'q':np.full((n,k['d']),-1,dtype=np.int16),'last':np.full(n,-1,dtype=np.int16)}

def tick(k,s,a):
    n=len(a);ix=np.arange(n);A=len(k['read']);D=s['D']
    if k['kind']=='K0':site=k['read'][a]
    elif k['kind']=='LF4':site=k['read'][(s['hist'].sum(1)-a.astype(np.int64))%A]
    else:site=k['read'][(a+np.where(s['q']>=0,s['q']+1,0).sum(1))%A]
    raw=D[ix,site];guard=(raw==s['last']) & k['guard']
    out=np.where(guard,D[:,k['spare']],raw).astype(np.int16)
    if np.any(out==s['last']):raise ValueError('double')
    old=a.astype(np.int64) if not k['d'] else s['q'][:,0].copy()
    U=k['actions'][np.maximum(old,0)].copy()
    if np.any(old<0):U[old<0]=k['S']
    s['D']=np.take_along_axis(D,U,axis=1)
    if k['kind']=='LF4':s['hist']=np.column_stack((s['hist'][:,1:],a))
    if k['d']:s['q']=np.column_stack((s['q'][:,1:],a))
    s['last']=out
    return out,guard

def warm(k,opening,n):
    s=initial(k,1)
    for a in opening:tick(k,s,np.array([a],dtype=np.uint8))
    return {name:np.repeat(v,n,axis=0) for name,v in s.items()}

def codec(k,seq):
    s=initial(k,1);out=[]
    for a in seq:out.append(int(tick(k,s,np.array([a],dtype=np.uint8))[0][0]))
    return out

def evolve_auto(target,phase,length,count,eq,t,horizon):
    """Pure deterministic potential, returns alive/new phase/counter/kill stage."""
    phase=phase.copy();length=length.copy();count=count.copy();killstage=phase.copy()
    alive=np.ones(len(eq),dtype=bool)
    if target=='T1':
        wanted=not(t<4 or 8<=t<12);alive=eq==wanted
        killstage[:]=0 if t<4 else 1 if t<8 else 2 if t<12 else 3
    elif target=='T2':
        old=phase.copy();same=(eq & ((old==1)|(old==3)))|(~eq & ((old==0)|(old==2)))
        transition=~same & (old<4)
        phase[transition]+=1;length=np.where(same,length+1,np.where(transition,1,length))
        limits=np.array([6,8,6,13,99]);alive=(length<=limits[np.minimum(phase,4)])
        # A mismatch in final run cannot restart it; this event has exactly two bursts.
        alive &= ~((old==3)&~eq)
        accepted=(phase==3)&(length>=13);phase[accepted]=4
        phase[old==4]=4;alive[old==4]=True
        # At the final horizon all incomplete paths die.
        if t==horizon-1:alive &= phase==4
        killstage=np.minimum(old,3)
    elif target in ('T3','ANY13'):
        if target=='T3':
            if t>0:count+=eq
            alive=count+(horizon-t-1)>=18
        else:
            length=np.where(eq,length+1,0);phase=np.maximum(phase,(length>=13).astype(np.int16))
            alive=(phase>0)|(length+horizon-t-1>=13)
            if t==horizon-1:alive &= phase>0
        killstage[:]=3
    else:raise ValueError(target)
    return alive,phase,length,count,killstage

def smc(k,book,opening,source,target,particles,seed,rate=1/12,independent_key=None,direct=False,control=None):
    """No output-dependent proposals, no pruning beyond exact automaton death."""
    begin=time.monotonic();r=rng('smc',seed);n=particles
    horizon=25 if target=='T1' else 65 if control=='K0single' else 25 if control=='LF4k2' else 33
    left=warm(k,opening,n);right=warm(independent_key or k,opening,n)
    cx=np.full(n,book.context(opening),dtype=np.int64);cy=cx.copy()
    edited=np.ones(n,dtype=bool);phase=np.zeros(n,dtype=np.int16);length=np.zeros(n,dtype=np.int16);count=np.zeros(n,dtype=np.int16)
    run_m=np.full(n,-1,dtype=np.int16);run_plain=np.zeros(n,dtype=np.int16);run_ticks=np.zeros(n,dtype=np.int16)
    # Per-particle free-site two-edit schedule for the historical LF4 control.
    if control=='LF4k2':
        e1=r.integers(0,25,n);e2=r.integers(0,24,n);e2+=e2>=e1
    else:e1=e2=np.zeros(n,dtype=np.int16)
    estimate=1.;stage_bits=np.zeros(4);fractions=[];dead_tick=None
    for t in range(horizon):
        if source=='S1':edited[:]=(t<4 or 8<=t<12)
        elif control=='K0single':edited[:]=(t==0)
        elif control=='LF4k2':edited=(t==e1)|(t==e2)
        elif t:
            u=r.random(n);edited=np.where(edited,u>=1/3,u<rate)
        a=book.draw(cx,r);b=a.copy();ix=np.flatnonzero(edited)
        if len(ix):
            if control=='LF4k2':
                v=r.integers(0,book.A-1,len(ix));v+=v>=a[ix];b[ix]=v
            elif control=='K0single':
                # Historical independent single-character fragment: unigram conditional unequal.
                b[ix]=book.draw(np.zeros(len(ix),dtype=np.int64),r,a[ix]) if False else draw_unigram(book,a[ix],r)
            else:b[ix]=book.draw(cy[ix],r,a[ix])
        cx=(cx%(book.A**2))*book.A+a;cy=(cy%(book.A**2))*book.A+b
        m_before=np.count_nonzero(left['D']!=right['D'],axis=1)
        out,_=tick(k,left,a);out2,_=tick(independent_key or k,right,b);eq=out==out2
        old_phase=phase.copy()
        if control=='K0single' and t==0:
            alive=np.ones(n,dtype=bool);killstage=np.zeros(n,dtype=np.int16)
        else:alive,phase,length,count,killstage=evolve_auto(target,phase,length,count,eq,t,horizon)
        if target=='T2':
            starting=(old_phase==2)&eq;run_m[starting]=m_before[starting]
            inrun=(phase==3)|((phase==4)&(old_phase!=4))
            run_plain+=inrun&(a==b);run_ticks+=inrun
        if direct:
            # Direct is ordinary independent paths: dead particles are tagged, never resampled.
            if t==0:ever_alive=alive.copy()
            else:ever_alive &= alive
            continue
        survive=np.flatnonzero(alive);f=len(survive)/n;fractions.append(f)
        if f==0:estimate=0.;dead_tick=t;break
        loss=-math.log2(f)
        if loss:
            deaths=np.bincount(killstage[~alive],minlength=4)[:4];stage_bits+=loss*deaths/deaths.sum()
        estimate*=f
        take=survive[r.integers(len(survive),size=n)]
        for s in (left,right):
            for name in s:s[name]=s[name][take]
        cx=cx[take];cy=cy[take];edited=edited[take];phase=phase[take];length=length[take];count=count[take]
        run_m=run_m[take];run_plain=run_plain[take];run_ticks=run_ticks[take];e1=e1[take];e2=e2[take]
    if direct:estimate=float(ever_alive.mean())
    result=dict(seed=seed,particles=n,estimate=estimate,extinct=estimate==0,dead_tick=dead_tick,survival=fractions,
                stage_bits=stage_bits,seconds=time.monotonic()-begin)
    if target=='T2' and estimate:
        result['diagnostic']=dict(moved_mean=float(run_m.mean()),identity_fraction=float((run_m==0).mean()),plaintext_equal_fraction=float(run_plain.sum()/run_ticks.sum()))
    return plain(result)

def draw_unigram(book,exclude,r):
    cf=book.cdfs[0][0].astype(np.int64);before=np.where(exclude>0,cf[np.maximum(exclude.astype(int)-1,0)],0)
    mass=cf[exclude]-before;u=(r.random(len(exclude))*(cf[-1]-mass)).astype(np.int64);u+=np.where(u>=before,mass,0)
    return np.searchsorted(cf,u,side='right').astype(np.uint8)

def independent_codec(k,seq,decode=False):
    """Independent scalar face->location representation, with explicit inverses."""
    N=len(k['deck']);A=len(k['read']);loc=np.argsort(k['deck']).tolist();invs=[np.argsort(u).tolist() for u in k['actions']];sinv=np.argsort(k['S']).tolist()
    hist=[];queue=[None]*k['d'];last=None;out=[]
    for value in seq:
        shift=0 if k['kind']=='K0' else sum(hist) if k['kind']=='LF4' else sum(x+1 for x in queue if x is not None)
        sites=[int(k['read'][(shift-a if k['kind']=='LF4' else a+shift)%A]) for a in range(A)]
        sites=[k['spare'] if k['guard'] and last is not None and loc[last]==p else p for p in sites]
        a=sites.index(loc[value]) if decode else int(value)
        face=int(value) if decode else loc.index(sites[a]);out.append(a if decode else face)
        old=a if not queue else queue.pop(0);move=sinv if old is None else invs[old];loc=[move[p] for p in loc]
        if queue is not None and k['d']:queue.append(a)
        if k['kind']=='LF4':hist=(hist+[a])[-3:]
        if last==face:raise ValueError('independent double')
        last=face
    return out

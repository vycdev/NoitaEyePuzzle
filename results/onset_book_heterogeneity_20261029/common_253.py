"""Step 253: saved synthetic rows, conditional book exchangeability only."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_k]='1'
import collections, datetime, hashlib, itertools, json, math, time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.stats import beta

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
GEN=OUT/'generated'
START=datetime.datetime.fromisoformat('2026-10-29T18:50:24+00:00')
CAP=12600
NS=253000000
OPEN=(24,24,24,5,9,5,20,20,20)
LENGTHS=(98,102,117,101,136,123,118,119,113)
BOOKLANG={1342:'en',1400:'en',5186:'en',7000:'fi',11940:'fi',13691:'fi',13920:'fi',36190:'fi',45046:'fi'}
CAN=ROOT/'results/canonical_saved_card_census_20261029'
CANB=Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated')
TB=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029')
TBID='tb3_fresh_onset_baseline|main_v2|TB3|none'

def dump(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def lines(p):
    with Path(p).open() as f:
        for line in f:yield json.loads(line)
def write_lines(p,rows):
    with Path(p).open('w') as f:
        for r in rows:f.write(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def digest(p):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return dict(path=str(p),bytes=p.stat().st_size,sha256=h.hexdigest())
def check_pin(x):
    actual=digest(x['path'])
    assert actual['bytes']==x['bytes'] and actual['sha256']==x['sha256'],('hash',x['path'])
    return actual
def objhash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def checkpoint(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
    r=dict(stage=stage,utc=now.isoformat(),charged_seconds=elapsed,**kw)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
    print(json.dumps(r),flush=True)
    if elapsed>=CAP:raise TimeoutError('3.5 hour measured-awake cap (UTC charged conservatively)')
    return r
def keyhash(q):
    return objhash({k:q['key'][k] for k in ('id','deck','read','actions','fast') if k in q['key']})
def texthash(q):return hashlib.sha256(json.dumps(q['pt'],separators=(',',':')).encode()).hexdigest()
def identity(q):return (q['id'],q.get('control'),q['trial'])
def cid(source,q):
    return '|'.join((source,q['stage'],q['id'],'none' if q.get('control') is None else 'shuffle' if q['control'] else 'original'))

def predicates(bnum,bden,cnum,cden,s2,early):
    corner=bnum*125>=13863*bden and s2<=66
    onset=corner and cnum*2500000>=81272831*cden and s2>0 and early*1000<=227*s2
    return dict(corner=bool(corner),onset=bool(onset))

def recount(S):
    assert tuple(map(len,S))==LENGTHS
    assert all(type(v) is int and 0<=v<83 for s in S for v in s)
    hist=np.array([np.bincount(s[o:],minlength=83) for s,o in zip(S,OPEN)],dtype=np.int64)
    nn=np.array([len(s)-o for s,o in zip(S,OPEN)],dtype=np.int64);n=int(nn.sum());total=hist.sum(axis=0)
    bn=83*int(total@total)-n*n
    cn=83*(int(total@total)-int((hist*hist).sum()))-(n*n-int(nn@nn))
    lag=[0]*64;opp=[0]*64
    for a,b in itertools.combinations(S,2):
        d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
        if not 0<d<min(len(a),len(b)):continue
        for k in range(1,min(65,len(a)-d,len(b)-d)):
            opp[k-1]+=1;lag[k-1]+=a[d+k]==b[d+k]
    s2=sum(lag[:32]);early=sum(lag[:8]);v=dict(b_num=bn,b_den=n,C6_num=cn,C6_den=n,S2=s2,early=early,lag_counts=lag,opportunities=opp)
    v.update(predicates(bn,n,cn,n,s2,early));return v

def designs(rows):
    result=[]
    for lang in ('en','fi'):
        rr=[r for r in rows if r['language']==lang]
        books=sorted({r['book'] for r in rr})
        result.append(dict(language=lang,books=books,ns=[sum(r['book']==b for r in rr) for b in books]))
    return result

def totals(rows,design,response):
    return [[sum(r[response] for r in rows if r['language']==d['language'] and r['book']==b) for b in d['books']] for d in design]

def integer_stat(design,ms):
    """Pearson = sum(weights*x^2)/scale - constant, exact rational ordering."""
    fw=[];const=F(0)
    for d,m in zip(design,ms):
        N=sum(d['ns'])
        fw.extend([F(N*N,n*m*(N-m)) if 0<m<N and len(d['ns'])>1 else F(0) for n in d['ns']])
        if 0<m<N and len(d['ns'])>1:const+=F(N*m,N-m)
    scale=math.lcm(*(v.denominator for v in fw));w=np.array([int(v*scale) for v in fw],dtype=np.int64)
    ns=sum((d['ns'] for d in design),[])
    bound=sum(int(a)*n*n for a,n in zip(w,ns));assert bound<2**62,('integer stat overflow bound',bound)
    return w,scale,const
def statistic(design,xs):
    w,scale,const=integer_stat(design,[sum(x) for x in xs]);xx=np.array(sum(xs,[]),dtype=np.int64)
    score=int((xx*xx)@w);return score,w,scale,const,float(F(score,scale)-const)

def allocation(rng,ns,m,B):
    rem=np.full(B,m,dtype=np.int64);left=sum(ns);columns=[]
    for n in ns[:-1]:
        x=rng.hypergeometric(n,left-n,rem);columns.append(x);rem=rem-x;left-=n
    columns.append(rem)
    return np.stack(columns,axis=1)

def paired_allocations(rng,design,corner_m,onset_m,B):
    """Uniformly permute whole nested (corner,onset) vectors; no row splitting."""
    cs=[];ys=[]
    for d,m,k in zip(design,corner_m,onset_m):
        c=allocation(rng,d['ns'],m,B);rem=np.full(B,k,dtype=np.int64);left=np.full(B,m,dtype=np.int64);yy=[]
        for j in range(len(d['ns'])-1):
            z=np.zeros(B,dtype=np.int64);ok=left>0
            z[ok]=rng.hypergeometric(c[ok,j],left[ok]-c[ok,j],rem[ok]);yy.append(z);rem-=z;left-=c[:,j]
        yy.append(rem);cs.append(c);ys.append(np.stack(yy,axis=1))
    return np.concatenate(cs,axis=1),np.concatenate(ys,axis=1)

def state_count(ns,m):
    dp=[1]+[0]*m
    for n in ns:
        dp=[sum(dp[max(0,k-n):k+1]) for k in range(m+1)]
    return dp[m]
def enumerate_allocations(ns,m):
    if len(ns)==1:
        if 0<=m<=ns[0]:yield (m,),math.comb(ns[0],m)
        return
    for x in range(max(0,m-sum(ns[1:])),min(ns[0],m)+1):
        for tail,w in enumerate_allocations(ns[1:],m-x):yield (x,)+tail,math.comb(ns[0],x)*w

EXACT_LIMIT=250000
def exact_tail(design,xs):
    obs,w,scale,const,T=statistic(design,xs);ms=[sum(x) for x in xs]
    sizes=[state_count(d['ns'],m) for d,m in zip(design,ms)]
    if math.prod(sizes)>EXACT_LIMIT:return None
    lists=[list(enumerate_allocations(d['ns'],m)) for d,m in zip(design,ms)]
    numerator=denominator=0;states=0
    for parts in itertools.product(*lists):
        xx=sum((list(p[0]) for p in parts),[]);weight=math.prod(p[1] for p in parts)
        score=sum(int(a)*x*x for a,x in zip(w,xx));denominator+=weight;states+=1
        if score>=obs:numerator+=weight
    assert denominator==math.prod(math.comb(sum(d['ns']),m) for d,m in zip(design,ms))
    return dict(method='exact weighted allocation enumeration',p=float(F(numerator,denominator)),tail_numerator=str(numerator),tail_denominator=str(denominator),states=states,statistic=T,score=obs,scale=scale,constant=str(const),degenerate=not bool(w.any()))

def cp(k,n,alpha=.05):
    return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]
def lower95(k,n):return float(beta.ppf(.05,k,n-k+1)) if k else 0.
def holm(tests):
    ordered=sorted(enumerate(tests),key=lambda v:(v[1]['p'],v[0]));running=0.
    for rank,(i,t) in enumerate(ordered):
        running=max(running,min(1.,(len(tests)-rank)*t['p']));t['holm_p']=running;t['reject_01']=running<=.01
    return tests

def tables(rows,tests):
    """The production exporter, also called by rehearsal and clean regeneration."""
    ts={(t['cohort'],t['response']):t for t in tests};book=[];coh=[]
    for c in sorted({r['cohort'] for r in rows}):
        rr=[r for r in rows if r['cohort']==c]
        for response in ('corner','onset'):
            t=ts[c,response];dd=designs(rr);effects=[]
            for d in dd:
                lang=d['language'];lr=[r for r in rr if r['language']==lang];allm=sum(r[response] for r in lr)
                rates=[]
                for b,n in zip(d['books'],d['ns']):
                    m=sum(r[response] for r in lr if r['book']==b);rates.append(m/n)
                    book.append(dict(cohort=c,step=rr[0]['step'],language=lang,book=b,response=response,n=n,events=m,rate=m/n,leave_one_book_out_events=allm-m,leave_one_book_out_n=len(lr)-n,leave_one_book_out_rate=(allm-m)/(len(lr)-n) if len(lr)>n else None,p=t['p'],holm_p=t['holm_p'],reject_01=t['reject_01']))
                effects.append(dict(language=lang,n=len(lr),events=allm,rate=allm/len(lr),book_rate_range=max(rates)-min(rates),degenerate=allm in (0,len(lr)) or len(d['books'])==1))
            coh.append(dict(**t,n=len(rr),events=sum(r[response] for r in rr),rate=sum(r[response] for r in rr)/len(rr),language_effects=effects,pearson_V=math.sqrt(max(0,t['statistic'])/len(rr))))
    return book,coh

def finalize(directory,expected,expected_hash,worker_exit=0,deadline=False):
    """Close-and-verify route: failure never emits a certified study."""
    directory=Path(directory);status='PASS';reason=None
    try:
        if worker_exit!=0:raise RuntimeError('worker exit '+str(worker_exit))
        if deadline:raise TimeoutError('deadline')
        p=directory/'rows.jsonl'
        if not p.exists():raise FileNotFoundError('rows missing')
        if digest(p)['sha256']!=expected_hash:raise AssertionError('corrupt row hash')
        rows=list(lines(p));ids=[r['uid'] for r in rows]
        if len(ids)!=len(set(ids)):raise AssertionError('duplicate row')
        if set(ids)!=set(expected):raise FileNotFoundError('missing/extra row identity')
        for r in rows:
            if r.get('book') not in BOOKLANG or BOOKLANG[r['book']]!=r['language']:raise AssertionError('absent/invalid book')
            if r['S2']!=sum(r['lag_counts'][:32]) or r['early']!=sum(r['lag_counts'][:8]):raise AssertionError('corrupt count')
            assert predicates(r['b_num'],r['b_den'],r['C6_num'],r['C6_den'],r['S2'],r['early'])=={k:r[k] for k in ('corner','onset')},'predicate'
        tests=read(directory/'tests.json')
        menu={(r['cohort'],k) for r in rows for k in ('corner','onset')}
        if len(tests)!=len(menu) or {(t['cohort'],t['response']) for t in tests}!=menu:raise FileNotFoundError('missing/extra test')
        footer=read(directory/'footer.json')
        assert footer['rows']==len(rows) and footer['tests']==len(tests) and footer['worker_exit']==0 and footer['complete'] is True,'footer'
        for t in tests:
            rr=[r for r in rows if r['cohort']==t['cohort']];d=designs(rr);x=totals(rr,d,t['response']);st=statistic(d,x)
            assert abs(st[-1]-t['statistic'])<1e-12,'statistic'
            assert 0<=t['p']<=1,'p'
        holm(tests);book,cohort=tables(rows,tests)
        dump(directory/'BOOK_TABLE.json',book);dump(directory/'COHORT_TABLE.json',cohort)
    except (FileNotFoundError,TimeoutError,RuntimeError) as e:status='INCOMPLETE';reason=str(e)
    except (AssertionError,KeyError,ValueError,TypeError) as e:status='DISCREPANCY';reason=str(e)
    result=dict(status=status,reason=reason,rows=len(expected) if status=='PASS' else None,tests=len(tests) if status=='PASS' else None,worker_exit=worker_exit)
    dump(directory/'FINALIZER.json',result);return result

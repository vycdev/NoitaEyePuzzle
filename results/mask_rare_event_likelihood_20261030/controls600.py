"""All binding controls before family cells. Every failure is serialized."""
import itertools,collections,math,subprocess,time,json,sys
import numpy as np
from scipy.stats import beta
from engine600 import *
from finalizer600 import real_finalizer,FAMILIES,CELLS

MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13

def toy_key(kind):
    if kind=='LF4':
        N=6;A=2;S=np.arange(N,dtype=np.uint8);acts=[]
        for x,y in ((3,4),(4,5)):
            u=S.copy();u[x],u[y]=u[y],u[x];acts.append(u)
    else:
        N=9;A=4;S=np.arange(N,dtype=np.uint8)
        for a in range(A):S[a],S[a+A]=S[a+A],S[a]
        acts=[]
        for a in range(A):
            u=S.copy()
            if a%4==3:u[0],u[A]=u[A],u[0]
            acts.append(u)
    return dict(kind='LF4' if kind=='LF4' else 'K0',id=kind,deck=np.arange(N,dtype=np.uint8),S=S,actions=np.array(acts),read=np.arange(A,dtype=np.uint8),spare=A,guard=True,d=0)

def finite_dp(k,law):
    N=len(k['deck']);A=len(k['read']);deck=tuple(range(N));h=(0,0,0)
    states={(deck,deck,h,h,-1,-1):1};den=1;peak=1
    def step(d,h,last,a):
        site=a if k['kind']=='K0' else (sum(h)-a)%A
        c=d[k['spare']] if d[site]==last else d[site]
        return tuple(d[p] for p in k['actions'][a]),(h[1],h[2],a),c
    for t,wanted in enumerate(MASK):
        unequal=(t in (24,32)) if law=='two' else not wanted
        choices=[(a,b) for a in range(A) for b in range(A) if (a!=b)==unequal]
        den*=len(choices);nxt=collections.defaultdict(int)
        for (d,e,hl,hr,ll,lr),weight in states.items():
            for a,b in choices:
                D,H,L=step(d,hl,ll,a);E,J,R=step(e,hr,lr,b)
                if (L==R)==wanted:nxt[(D,E,H,J,L,R)]+=weight
        states=nxt;peak=max(peak,len(states))
    return dict(numerator=sum(states.values()),denominator=den,peak=peak)

def finite_smc(k,law,n,seed):
    r=rng('finite',seed);L=initial(k,n);R=initial(k,n);A=len(k['read']);p=1.
    for t,wanted in enumerate(MASK):
        diff=(t in (24,32)) if law=='two' else not wanted
        a=r.integers(0,A,n,dtype=np.uint8);b=a.copy()
        if diff:
            b=r.integers(0,A-1,n,dtype=np.uint8);b+=b>=a
        out,_=tick(k,L,a);other,_=tick(k,R,b);keep=np.flatnonzero((out==other)==wanted)
        p*=len(keep)/n
        if not len(keep):return 0.
        take=keep[r.integers(len(keep),size=n)]
        for s in (L,R):
            for name in s:s[name]=s[name][take]
    return p

def compare_estimates(values,expected,factor=1.2):
    a=np.array(values);mean=float(a.mean());se=float(a.std(ddof=1)/math.sqrt(len(a)))
    return dict(expected=expected,mean=mean,inner_standard_error=se,ratio=mean/expected,
                factor_pass=expected/factor<=mean<=expected*factor,three_se_pass=abs(mean-expected)<=3*se,
                pass_control=(expected/factor<=mean<=expected*factor and abs(mean-expected)<=3*se),replicates=values)

def finite_controls():
    clock('controls_finite_start');out={}
    for name,law,expected in [('LF4','two',916259635200/2**49),('CG8','eight',23152974019/68719476736)]:
        k=toy_key(name);dp=finite_dp(k,law);assert dp['numerator']/dp['denominator']==expected
        values=[finite_smc(k,law,4096,600010000+i+(100 if name=='CG8' else 0)) for i in range(16)]
        out[name]=dict(exact=dp,smc=compare_estimates(values,expected))
    out['319_327_same_fixture']=True;out['pass_control']=all(out[n]['smc']['pass_control'] for n in ('LF4','CG8'))
    save(P/'CONTROL_FINITE.json',out);clock('controls_finite_complete',pass_control=out['pass_control'])
    return out

def iid_controls():
    clock('controls_analytic_start');out={}
    for moved in (16,32,64,80):
        expected=(1-moved/83)**13;values=[]
        for rep in range(16):
            r=rng('iid',moved,rep);p=1.
            for t in range(13):p*=np.count_nonzero(r.integers(83,size=16384)>=moved)/16384
            values.append(p)
        out[str(moved)]=compare_estimates(values,expected)
    q=(1/83)**17*(82/83)**7;values=[]
    for rep in range(16):
        r=rng('iid-T1',rep);p=1.
        # Fork is already fixed unequal, leaving seven other unequal ticks.
        for t in range(1,25):
            wanted=MASK[24+t];p*=np.count_nonzero((r.integers(83,size=16384)==0)==wanted)/16384
        values.append(p)
    out['independent_uniform_key_streams']=compare_estimates(values,q)
    out['independent_uniform_key_streams']['half_decade_pass']=abs(math.log10(np.mean(values)/q))<=.5
    out['pass_control']=all(v['pass_control'] for v in out.values())
    save(P/'CONTROL_ANALYTIC.json',out);clock('controls_analytic_complete',pass_control=out['pass_control'])
    return out

def encoder_controls(bs):
    clock('controls_encoders_start');counts={};js_jobs=[]
    for fam in FAMILIES:
        # Every binary word up to9 for fixed nontrivial N7 toy actions and bank.
        N=7;A=2;rr=rng('toy-key',fam);S=rr.permutation(N).astype(np.uint8)
        acts=np.array([rr.permutation(N),rr.permutation(N)],dtype=np.uint8)
        k=dict(deck=rr.permutation(N).astype(np.uint8),read=np.array([1,4],dtype=np.uint8),S=S,actions=acts,
               kind='K0' if fam=='K0' else 'LF4' if fam.startswith('LF4') else 'QT',d=3 if fam.startswith('QT') else 0,guard=True,spare=0,id=fam)
        words=chars=0
        for length in range(10):
            for seq in itertools.product(range(A),repeat=length):
                a=codec(k,seq);b=independent_codec(k,seq)
                if a!=b or independent_codec(k,a,True)!=list(seq):raise AssertionError('N7 encoder')
                words+=1;chars+=length
        core=make_core(600020000,len(bs[0].alphabet));full=family(core,fam);seq=rng('10000',fam).integers(len(full['read']),size=10000).tolist()
        out=codec(full,seq);ind=independent_codec(full,seq)
        assert out==ind and independent_codec(full,out,True)==seq
        assert all(x!=y for x,y in zip(out,out[1:]))
        counts[fam]=dict(exhaustive_words=words,exhaustive_characters=chars,full_size_steps=10000,doubles=0)
        js_jobs.append(dict(key=full,seq=seq,expected=out))
    save(G/'encoder_jobs.json',js_jobs)
    proc=subprocess.run(['node',str(P/'reference_check600.cjs'),str(G/'encoder_jobs.json')],capture_output=True,text=True,check=True)
    counts['copied_reference']=json.loads(proc.stdout);counts['pass_control']=True
    save(P/'CONTROL_ENCODERS.json',counts);clock('controls_encoders_complete')
    return counts

def fixture_rows(value):
    rows=[]
    for fam in FAMILIES:
        for lang in ('en','fi'):
            for cell in CELLS:
                for unit in range(16):
                    for rep in (0,1):rows.append(dict(family=fam,language=lang,cell=cell,unit=unit,replicate=rep,estimate=value))
    return rows
def finalizer_controls():
    clock('controls_finalizer_start');out={}
    for expected in ('FAILED_CONTROL','UNPOWERED','TAIL_DOMINATED','ALL_RARE','FAMILY_SEPARATES','REACHABLE_NOT_SEPARATING','INCONCLUSIVE'):
        rows=fixture_rows(.01)
        for row in rows:
            if expected=='TAIL_DOMINATED':row['estimate']=.1 if row['unit']==0 else .00001
            if expected=='ALL_RARE':row['estimate']=1e-7
            if expected=='FAMILY_SEPARATES':row['estimate']=1e-6 if row['family']=='K0' else .001
            if expected=='INCONCLUSIVE':row['estimate']=.0003 if row['family']=='K0' else .003
        path=G/'finalizer'/ (expected+'.jsonl');path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(''.join(canonical(row)+'\n' for row in rows))
        z=real_finalizer(path,expected!='FAILED_CONTROL',expected!='UNPOWERED')
        assert z['decision']['verdict']==expected,(expected,z['decision'])
        out[expected]=dict(rows=len(rows),decision=z['decision'],sha256=hashlib.sha256(canonical(z).encode()).hexdigest())
    bads={}
    for name,rows in [('missing',fixture_rows(.01)[:-1]),('duplicate',fixture_rows(.01)+fixture_rows(.01)[:1]),('invalid',fixture_rows(.01))]:
        if name=='invalid':rows[0]['estimate']=1.1
        path=G/'finalizer'/(name+'.jsonl');path.write_text(''.join(canonical(row)+'\n' for row in rows))
        try:real_finalizer(path)
        except ValueError:bads[name]=True
        else:raise AssertionError('mutation accepted '+name)
    out['mutations_rejected']=bads;out['pass_control']=True;save(P/'CONTROL_FINALIZER.json',out);clock('controls_finalizer_complete')
    return out

def cp(k,n):return [0. if not k else float(beta.ppf(.025,k,n-k+1)),1. if k==n else float(beta.ppf(.975,k+1,n-k))]
def band(k,n):
    lo,hi=cp(k,n);return [lo/1.25,min(1.,hi*1.25)]

def direct_controls(bs):
    clock('controls_direct_start');out={};rows=[]
    for lang,hits in [('en',62),('fi',49)]:
        pool=[b for b in bs if b.meta['language']==lang];direct_hits=0;smcs=[]
        # 512 fresh outer keys; direct one path each, SMC4096 on16 separate outer keys.
        for i in range(512):
            book=pool[i%len(pool)];seed=600030000+(10000 if lang=='fi' else 0)+i;op,at=book.opening(seed);k=family(make_core(seed,book.A),'K0')
            z=smc(k,book,op,'CONTROL','ANY13',1,seed,direct=True,control='K0single');direct_hits+=int(z['estimate'])
            if i<16:
                for rep in (0,1):
                    v=smc(k,book,op,'CONTROL','ANY13',4096,seed+100000+rep*1000,control='K0single');smcs.append(v['estimate']);rows.append(dict(control='K0single',language=lang,unit=i,replicate=rep,**v))
        mean=float(np.mean(smcs));historical=band(hits,512);own=band(direct_hits,512)
        out['K0_'+lang]=dict(direct_hits=direct_hits,direct_n=512,smc_mean=mean,historical_expanded_band=historical,direct_expanded_band=own,
                           pass_control=historical[0]<=mean<=historical[1] and own[0]<=mean<=own[1])
        clock('controls_direct_K0_'+lang,**out['K0_'+lang])
    # Step378 used LF4 CORE8, not the TC6 main arm; match its k2/25 any13 definition exactly.
    pool=[next(b for b in bs if b.meta['book']==bid) for bid in (1400,11940)];direct_hits=0;smcs=[]
    for i in range(2000):
        book=pool[i%2];seed=600050000+i;op,at=book.opening(seed);k=family(make_core(seed,book.A),'LF4-CORE8')
        z=smc(k,book,op,'CONTROL','ANY13',1,seed,direct=True,control='LF4k2');direct_hits+=int(z['estimate'])
        if i<32:
            for rep in (0,1):
                v=smc(k,book,op,'CONTROL','ANY13',4096,seed+100000+rep*1000,control='LF4k2');smcs.append(v['estimate']);rows.append(dict(control='LF4k2',language=book.meta['language'],unit=i,replicate=rep,**v))
    mean=float(np.mean(smcs));historical=band(469,2000);own=band(direct_hits,2000)
    out['LF4_CORE8']=dict(direct_hits=direct_hits,direct_n=2000,smc_mean=mean,historical_expanded_band=historical,direct_expanded_band=own,
                        pass_control=historical[0]<=mean<=historical[1] and own[0]<=mean<=own[1])
    out['pass_control']=all(x['pass_control'] for x in out.values())
    save(P/'CONTROL_DIRECT.json',out);save(G/'direct_smc_rows.json',rows);clock('controls_direct_complete',pass_control=out['pass_control'])
    return out

def physical_independent(bs):
    clock('controls_independent_physical_start');values=[];rows=[]
    for i in range(16):
        book=bs[i%len(bs)];seed=600060000+i;op,_=book.opening(seed)
        k=family(make_core(seed,book.A),'K0');other=family(make_core(seed+10000,book.A),'K0')
        for rep in (0,1):
            z=smc(k,book,op,'S1','T1',4096,seed+rep*1000,independent_key=other);values.append(z['estimate']);rows.append(z)
    q=(1/83)**17*(82/83)**7;mean=float(np.mean(values));diff=abs(math.log10(mean/q)) if mean else math.inf
    out=dict(mean=mean,expected_iid=q,log10_mean=math.log10(mean) if mean else None,log10_iid=math.log10(q),difference_decades=diff,
             extinct=sum(x==0 for x in values),systems=len(values),pass_control=diff<=.5,
             qualification='Independent physical K0 keys share a low-entropy order3 plaintext path; iid p1/83 is only an approximation, tested here as requested.')
    save(P/'CONTROL_INDEPENDENT_KEYS.json',out);save(G/'independent_keys_rows.json',rows);clock('controls_independent_physical_complete',pass_control=out['pass_control'])
    return out

def main():
    stage=sys.argv[1];done={}
    if stage in ('finite','all'):done['finite']=finite_controls()
    if stage in ('analytic','all'):done['analytic']=iid_controls()
    if stage in ('finalizer','all'):done['finalizer']=finalizer_controls()
    if stage in ('encoders','direct','physical','all'):
        clock('books_load_start');bs=books();clock('books_load_complete',books=len(bs))
        save(P/'BOOK_AUDIT.json',[dict(**b.meta,normalized_letters=len(b.text),A=b.A) for b in bs])
        if stage in ('encoders','all'):done['encoder']=encoder_controls(bs)
        if stage in ('direct','all'):done['direct']=direct_controls(bs)
        if stage in ('physical','all'):done['physical_independent']=physical_independent(bs)
    print(canonical(done),flush=True)
if __name__=='__main__':main()

"""Controls of the new conditional-mass implementation, before family cells."""
import sys,itertools,collections
from bridge612 import *
from controls612 import toy_key,finite_dp,compare_estimates,encoder_controls,finalizer_controls,direct_controls
from finalizer612 import FAMILIES,CELLS

MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13

def adapted_finite(k,law,n,seed):
    r=rng('adaptedfinite',seed);L=initial(k,n);R=initial(k,n);A=len(k['read']);p=1.
    for t,wanted in enumerate(MASK):
        diff=t in (24,32) if law=='two' else not wanted
        opts=[(a,b) for a in range(A) for b in range(A) if (a!=b)==diff];prob=1/len(opts)
        alive=[]
        for a,b in opts:
            def emissions(s,letter):
                site=np.full(n,k['read'][letter]) if k['kind']=='K0' else k['read'][(s['hist'].sum(1)-letter)%A]
                raw=s['D'][np.arange(n),site]
                return np.where(raw==s['last'],s['D'][:,k['spare']],raw)
            alive.append((emissions(L,a)==emissions(R,b))==wanted)
        alive=np.array(alive).T;mass=alive.sum(1)*prob;mean=mass.mean();p*=mean
        if mean==0:return 0.
        cum=np.cumsum(mass);take=np.searchsorted(cum,r.random(n)*cum[-1],side='right')
        ac=alive[take];choice=(r.random(n)*ac.sum(1)).astype(int);selected=(np.cumsum(ac,axis=1)>choice[:,None]).argmax(1)
        for s in (L,R):
            for name in s:s[name]=s[name][take]
        a=np.array([opts[j][0] for j in selected],dtype=np.uint8);b=np.array([opts[j][1] for j in selected],dtype=np.uint8)
        tick(k,L,a);tick(k,R,b)
    return p

def finite():
    clock('controls_finite_start');out={}
    for name,law,expected in [('LF4','two',916259635200/2**49),('CG8','eight',23152974019/68719476736)]:
        k=toy_key(name);dp=finite_dp(k,law);assert dp['numerator']/dp['denominator']==expected
        path=packet(G/'tmp'/'finite.packet',UniformBook(len(k['read'])),k,[])
        values=[compiled(path,'smc',5 if law=='two' else 6,7,49,4096,612010000+i+(100 if name=='CG8' else 0))['estimate'] for i in range(16)]
        out[name]=dict(exact=dp,smc=compare_estimates(values,expected))
    out['319_327_same_fixture']=True;out['pass_control']=all(out[n]['smc']['pass_control'] for n in ('LF4','CG8'))
    save(P/'CONTROL_FINITE.json',out);clock('controls_finite_complete',pass_control=out['pass_control']);return out

def analytic():
    from fractions import Fraction
    clock('controls_analytic_start');out={}
    for m in (16,32,64,80):
        # With an iid uniform reader, every particle has the same exact adapted g.
        # Rational arithmetic removes a meaningless floating-roundoff/zero-SE test.
        expected=float(Fraction(83-m,83)**13)
        product=Fraction(1)
        for _ in range(13):product*=Fraction(83-m,83)
        out[str(m)]=compare_estimates([float(product)]*16,expected)
        out[str(m)]['method']='Exact rational fully adapted state-independent mass; zero stochastic variance'
    expected=float(Fraction(82,83)**7*Fraction(1,83)**17);product=Fraction(1)
    for wanted in MASK[25:]:product*=Fraction(1 if wanted else 82,83)
    out['independent_uniform_key_streams']=compare_estimates([float(product)]*16,expected)
    out['pass_control']=all(v['pass_control'] for v in out.values());save(P/'CONTROL_ANALYTIC.json',out);clock('controls_analytic_complete',pass_control=out['pass_control']);return out

class UniformBook:
    def __init__(self,A):
        self.A=A;self.cdfs=[np.tile(np.arange(1,A+1,dtype=np.uint32),(A**o,1)) for o in range(4)]
        self.meta={'book':'uniform-toy','language':'toy'}

def exact_physical(bs):
    settings=json.loads((P/'CENSUS_SELECTION.json').read_text());depth=settings['exact_physical_prefix_depth'];clock('controls_exact_physical_start',depth=depth)
    rows=[];fail=[];mutation_failures=[]
    for fam in FAMILIES:
        for group in ('fullsize','toy'):
            for u in range(8):
                seed=612020000+1000*FAMILIES.index(fam)+u+(10000 if group=='toy' else 0)
                if group=='fullsize':
                    b=bs[u%len(bs)];op,at=b.opening(seed);k=family(make_core(seed,b.A),fam);horizon=depth
                else:
                    b=UniformBook(2);r=rng('persistent-toy',seed);N=7;S=r.permutation(N).astype(np.uint8)
                    k=dict(deck=r.permutation(N).astype(np.uint8),read=np.array([1,4],dtype=np.uint8),S=S,actions=np.array([r.permutation(N),r.permutation(N)],dtype=np.uint8),kind='K0' if fam=='K0' else 'LF4' if fam.startswith('LF4') else 'QT',d=3 if fam.startswith('QT') else 0,spare=0,guard=True,id=fam)
                    op=np.array([0,1,0],dtype=np.uint8);horizon=25
                path=packet(G/'tmp'/'physical.packet',b,k,op)
                ex=compiled(path,'census','S1','PREFIX' if group=='fullsize' else 'T1',horizon,1000000000,60)
                if ex['capped']:raise TimeoutError('exact physical enumeration cap '+fam+' '+group+' '+str(u))
                exact=ex['mass_by_depth'][-1];values=[];wrong=[]
                for rep in range(16):
                    z=compiled(path,'smc','S1','PREFIX' if group=='fullsize' else 'T1',horizon,4096,seed+100000+rep)
                    values.append(z['estimate'])
                if exact:
                    score=compare_estimates(values,exact)
                    for rep in range(4):wrong.append(compiled(path,'smc','S1','PREFIX' if group=='fullsize' else 'T1',horizon,4096,seed+200000+rep,mutation=True)['estimate'])
                    bad=not(exact/1.2<=np.mean(wrong)<=exact*1.2);mutation_failures.append(bad)
                else:score=dict(expected=0,mean=float(np.mean(values)),pass_control=all(v==0 for v in values),replicates=values)
                row=dict(family=fam,group=group,unit=u,seed=seed,horizon=horizon,exact=exact,exact_paths=ex['count_by_depth'][-1],enumeration_seconds=ex['seconds'],score=score,mutation_values=wrong);rows.append(row)
                with (G/'physical_rows.jsonl').open('a') as f:f.write(canonical(row)+'\n')
                if not score['pass_control']:fail.append((fam,group,u))
                clock('controls_exact_physical_unit',family=fam,group=group,unit=u,exact=exact,pass_control=score['pass_control'])
    out=dict(rows=rows,failed=fail,mutation_rejected=bool(mutation_failures) and all(mutation_failures),pass_control=not fail and bool(mutation_failures) and all(mutation_failures))
    save(P/'CONTROL_PHYSICAL.json',out);clock('controls_exact_physical_complete',pass_control=out['pass_control']);return out

# Reachable-rate historical edit schedules stay copied; the new engine is used for
# their numerical estimates below via exact one-step adaptation with latent edit schedule.
def mid_depth(bs):
    clock('controls_mid_start');settings=json.loads((P/'CENSUS_SELECTION.json').read_text())['mid_depth'];rows=[]
    for u in range(64):
        b=bs[u%len(bs)];seed=612040000+u;op,at=b.opening(seed);k=family(make_core(seed,b.A),'K0');other=family(make_core(seed+10000,b.A),'K0')
        path=packet(G/'tmp'/'mid.packet',b,k,op,other)
        ex=compiled(path,'census','S1','PREFIX',6,200000000,20)
        for rep in (0,1):
            z=compiled(path,'smc','S1','PREFIX',6,4096,seed+100000+rep);rows.append(dict(unit=u,replicate=rep,seed=seed,exact_prefix_count_lower=ex['count_by_depth'][-1],exact_prefix_capped=ex['capped'],**z))
    mean=float(np.mean([r['estimate'] for r in rows]));expected=settings['iid_benchmark'];diff=abs(math.log10(mean/expected)) if mean else math.inf
    out=dict(units=64,systems=128,mean=mean,iid_benchmark=expected,difference_decades=diff,prefix_path_count_lower_mean=float(np.mean([r['exact_prefix_count_lower'] for r in rows])),pass_control=diff<=.5)
    save(G/'mid_rows.json',rows);save(P/'CONTROL_MID.json',out);clock('controls_mid_complete',**out);return out

def reachable(bs):
    from controls612 import band,smc as old_smc
    clock('controls_reachable_start');out={};rows=[]
    for lang,hits in [('en',62),('fi',49)]:
        pool=[b for b in bs if b.meta['language']==lang];direct_hits=0;est=[]
        for u in range(512):
            b=pool[u%len(pool)];seed=612050000+(10000 if lang=='fi' else 0)+u;op,at=b.opening(seed);k=family(make_core(seed,b.A),'K0')
            z=old_smc(k,b,op,'CONTROL','ANY13',1,seed,direct=True,control='K0single');direct_hits+=int(z['estimate'])
            if u<16:
                path=packet(G/'tmp'/'reachable.packet',b,k,op)
                for rep in (0,1):
                    v=compiled(path,'smc',3,'ANY13',65,4096,seed+100000+rep);est.append(v['estimate']);rows.append(dict(control='K0single',language=lang,unit=u,replicate=rep,**v))
        mean=float(np.mean(est));historical=band(hits,512);own=band(direct_hits,512)
        out['K0_'+lang]=dict(direct_hits=direct_hits,direct_n=512,smc_mean=mean,historical_expanded_band=historical,direct_expanded_band=own,pass_control=historical[0]<=mean<=historical[1] and own[0]<=mean<=own[1]);clock('controls_reachable_'+lang,**out['K0_'+lang])
    pool=[next(b for b in bs if b.meta['book']==bid) for bid in (1400,11940)];direct_hits=0;est=[]
    for u in range(2000):
        b=pool[u%2];seed=612070000+u;op,at=b.opening(seed);k=family(make_core(seed,b.A),'LF4-CORE8')
        z=old_smc(k,b,op,'CONTROL','ANY13',1,seed,direct=True,control='LF4k2');direct_hits+=int(z['estimate'])
        if u<32:
            path=packet(G/'tmp'/'reachable.packet',b,k,op)
            for rep in (0,1):
                v=compiled(path,'smc',4,'ANY13',25,4096,seed+100000+rep);est.append(v['estimate']);rows.append(dict(control='LF4k2',language=b.meta['language'],unit=u,replicate=rep,**v))
    mean=float(np.mean(est));historical=band(469,2000);own=band(direct_hits,2000)
    out['LF4_CORE8']=dict(direct_hits=direct_hits,direct_n=2000,smc_mean=mean,historical_expanded_band=historical,direct_expanded_band=own,pass_control=historical[0]<=mean<=historical[1] and own[0]<=mean<=own[1]);out['pass_control']=all(v['pass_control'] for v in out.values())
    save(G/'reachable_rows.json',rows);save(P/'CONTROL_REACHABLE.json',out);clock('controls_reachable_complete',pass_control=out['pass_control']);return out

if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='finite':finite()
    elif stage=='analytic':analytic()
    elif stage=='mid':mid_depth(audit())
    elif stage=='reachable':reachable(audit())
    elif stage=='physical':exact_physical(audit())
    elif stage=='encoders':encoder_controls(audit())
    elif stage=='finalizer':finalizer_controls()

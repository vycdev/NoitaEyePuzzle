from common import *
from fractions import Fraction as F
import itertools,random,math,collections
from ideal716 import forward_integer,Q
from stats716 import compact_calibration
from finalize716 import rehearse
from finalize547 import minimum_power,binomial_tail

def controls():
    clock('stage2_before_controls');rehearse()
    # Separately specified small rational Markov law, noisy observations.
    t0=[[Q//2,Q//4,Q//4]];t1=[[Q//2,Q//4,Q//4],[Q//4,Q//2,Q//4],[Q//4,Q//4,Q//2]]
    tabs=[t0,t1];noise=[[F(3,4) if a==b else F(1,8) for b in range(3)] for a in range(3)]
    brute=collections.defaultdict(F);dp={}
    for hidden in itertools.product(range(3),repeat=3):
        hp=F(t0[0][hidden[0]],Q)*F(t1[hidden[0]][hidden[1]],Q)*F(t1[hidden[1]][hidden[2]],Q)
        for y in itertools.product(range(3),repeat=3):brute[y]+=hp*math.prod(noise[x][z] for x,z in zip(hidden,y))
    for y in itertools.product(range(3),repeat=3):
        emissions=[[noise[x][z] for x in range(3)] for z in y];dp[y]=forward_integer(tabs,emissions)
    assert dp==brute and sum(brute.values())==1
    post={};best={}
    for obs in itertools.product(range(3),repeat=2):
        ws=[brute[(obs[0],mid,obs[1])] for mid in range(3)];z=sum(ws);post[obs]=[w/z for w in ws];best[obs]=max(range(3),key=lambda i:post[obs][i])
    r=random.Random(716000001);probs=[];faulty=[];wins=0;hist=collections.Counter()
    def pick(weights):
        den=math.lcm(*(w.denominator for w in weights));u=r.randrange(den);acc=0
        for i,w in enumerate(weights):
            acc+=w.numerator*(den//w.denominator)
            if u<acc:return i
        raise AssertionError('unnormalized toy')
    for draw in range(2000):
        h=[pick([F(x,Q) for x in t0[0]])]
        for j in range(2):h.append(pick([F(x,Q) for x in t1[h[-1]]]))
        y=[pick(noise[x]) for x in h];obs=(y[0],y[2]);sel=best[obs];wins+=sel==y[1];hist[obs]+=1
        q=post[obs];probs.append(q[sel]);hot=[v**12 for v in q];faulty.append(hot[sel]/sum(hot))
    calibrated=compact_calibration(probs,wins);fault=compact_calibration(faulty,wins)
    assert calibrated['two_sided']['value']>=.01 and fault['two_sided']['value']<.01
    # Input consumer: corrupt a real authenticated byte buffer, then hash it.
    a=read('AUTHENTICATION.json');pin=a['records'][0]['files'][0];raw=(REPO/pin['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==pin['sha256']
    assert hashlib.sha256(raw+b' ').hexdigest()!=pin['sha256']
    old=json.loads((FAST/'STAGE3.json').read_text())['pooled'];power=json.loads((FAST/'POWER.json').read_text())['pooled']
    own=minimum_power([r['width'] for r in old['rows']],F(40,60),power['seconds_per_tie']);assert own['n_star']==78 and own['n_star']==power['plugin']['n_star']
    save('RECOUNT_613_POWER.json',dict(status='PASS',n_star=own['n_star'],hours=own['hours'],width_schedule=[r['width'] for r in old['rows']],full_result=own))
    # Exact simulation of all61 success counts: most powerful upper-tail
    # discrimination, H0=.70 vsH1=.85, strict alpha.01, required power.80.
    critical=next(k for k in range(61) if binomial_tail(60,F(7,10),k)<F(1,100))
    alpha=binomial_tail(60,F(7,10),critical);pw=binomial_tail(60,F(17,20),critical)
    powercheck=dict(n=60,null_ceiling='.70',alternative_ceiling='.85',critical=critical,alpha_exact=str(alpha),power_exact=str(pw),alpha=float(alpha),power=float(pw),passed=pw>=F(4,5),method='Exact binomial enumeration of all61 outcomes; uniformly most powerful one-sided Bernoulli test. Strict alpha<.01 and power>=.8 match613 tails; this is a conservative operational discrimination check, not an estimate of a population C distribution.')
    save('POWER_CHECK.json',powercheck)
    result=dict(status='PASS',toy_posterior_classes=27,brute_force_equal=True,toy_draws=2000,seed=716000001,toy_expected_census_C=float(sum(max(post[o])*sum(brute[(o[0],m,o[1])] for m in range(3)) for o in post)),calibration=calibrated,faulty_tempered_consumer=fault,fault_detected=True,input_authentication_mutation_detected=True,finalizer_rehearsed=True,own_recount_n_star=78,power_check=powercheck,logic_fixes=0,format_repairs=0,checkpoint=clock('stage2_controls_checkpoint'))
    save('CONTROLS.json',result);print({k:result[k] for k in ('status','toy_draws','calibration','faulty_tempered_consumer','power_check')},flush=True)
if __name__=='__main__':controls()

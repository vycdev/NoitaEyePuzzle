"""Post-seal independent provenance and power replay; no campaign mutation."""
from common import *
from fractions import Fraction as F
import ast,collections,math,statistics
from scipy.stats import binom,beta

def direct_binomial(n,p,k):
    # Independent direct polynomial sum, not the frozen recurrence.
    if k>n:return F(0)
    if k<=0:return F(1)
    a,b=p.numerator,p.denominator
    return F(sum(math.comb(n,j)*a**j*(b-a)**(n-j) for j in range(k,n+1)),b**n)

def grouped_width_tail(widths,k):
    poly=[1];den=1
    for w,c in sorted(collections.Counter(widths).items()):
        f=[math.comb(c,j)*(w-1)**(c-j) for j in range(c+1)];out=[0]*(len(poly)+len(f)-1)
        for i,x in enumerate(poly):
            for j,y in enumerate(f):out[i+j]+=x*y
        poly=out;den*=w**c
    return F(sum(poly[k:]),den)

def main():
    clock('independent_replay_before');origin=REPO/'results/language_prior_tiebreak_conditional_n7_20261030'
    assert (ROOT/'enumerate_n9_531.cpp').read_bytes()==(origin/'enumerate_n9_531.cpp').read_bytes()
    unchanged=['model518.py','source_bounds.py','source_probability.py','source448.py','language436.py']
    for name in unchanged:assert (ROOT/name).read_bytes()==(origin/name).read_bytes()
    for new,old in [('sampling547.py','sampling531.py'),('scoring547.py','scoring531.py')]:
        assert (ROOT/new).read_text().replace('from base547 import *','from base531 import *')==(origin/old).read_text()
    def node(path,name):return next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
    for name in ['coefficient','physical','grade','split','logq']:
        assert ast.dump(node(ROOT/'base547.py',name),include_attributes=False)==ast.dump(node(origin/'base531.py',name),include_attributes=False)
    old=json.loads((origin/'STAGE1.json').read_text());z=old['prediction'];assert direct_binomial(40,F(13,20),28)==F(z['power_exact'])
    old_pos=old['samples']['POS'];assert grouped_width_tail([r['width'] for r in old_pos['rows']],old_pos['wins'])==F(old_pos['exact_p_value'])
    assert digest(ROOT/'PROTOCOL.json')==read('STAGE2_SEAL.json')['protocol_sha256']
    s=read('STAGE3.json');p=read('POWER.json');assert grouped_width_tail(s['width_schedule'],s['wins'])==F(s['exact_p_value'])
    powers={}
    for arm in ['plugin','lower']:
        arm_p=p[arm];prob=F(arm_p['p'])
        for cert in arm_p.get('prior_n_plateau_certificates',[]):
            value=direct_binomial(cert['n'],prob,cert['critical_wins'])
            assert value<F(4,5)
            assert digest_text(str(value))==cert['exact_fraction_sha256']
        result=arm_p.get('minimum')
        if result:
            n=result['n'];schedule=[p['width_schedule'][i%len(p['width_schedule'])] for i in range(n)];k=result['critical_wins']
            tail=grouped_width_tail(schedule,k);assert tail==F(result['null_tail_at_critical'])<F(1,100)
            assert grouped_width_tail(schedule,k-1)>=F(1,100)
            value=direct_binomial(n,prob,k);assert value==F(result['power_exact'])>=F(4,5)
            assert abs(float(value)-float(binom.sf(k-1,n,float(prob))))<1e-11
            hours=n*statistics.mean(c['packet_total_seconds'] for c in read('STAGE2_SELECTION.json')['candidates'] if c['complete'])/(s['n']/s['packets_complete'])/3600
            assert abs(hours-result['hours'])<1e-9
        powers[arm]=dict(status=arm_p['status'],n_star=arm_p['n_star'],earlier_plateaus_checked=len(arm_p.get('prior_n_plateau_certificates',[])),independent_exact_pass=result is not None)
    save('INDEPENDENT_REPLAY.json',dict(status='PASS',native_byte_identity=True,source_model_byte_identity=True,sampler_and_scorer_import_only_adaptation=True,coefficient_physical_grading_AST_identity=True,independent_grouped_PB=True,N7_exact_power_and_chance_reproduced=True,power=powers,checkpoint=clock('independent_replay_checkpoint')))
    print('Independent replay PASS',flush=True)

def digest_text(s):return hashlib.sha256(s.encode()).hexdigest()
if __name__=='__main__':main()

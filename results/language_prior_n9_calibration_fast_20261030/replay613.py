"""Independent grouped polynomials, direct power sums and physical replay."""
from common import *
from base547 import physical,split
from fractions import Fraction as F
import ast,collections,math,statistics
from scipy.stats import beta,binom
OLD=REPO/'results/language_prior_n9_calibration_20261030'

def direct(n,p,k):
    if k>n:return F(0)
    a,b=p.numerator,p.denominator
    if a==0:return F(int(k<=0))
    # Independently sum downwards from the all-success coefficient. Unlike the
    # frozen ascending recurrence this never chooses a shorter-tail branch.
    term=a**n;num=term
    for j in range(n,max(k,1),-1):
        term=term*j*(b-a)//((n-j+1)*a);num+=term
    if k<=0:return F(1)
    return F(num,b**n)

def grouped(ws,k):
    poly=[1];den=1
    for w,c in sorted(collections.Counter(ws).items()):
        f=[math.comb(c,j)*(w-1)**(c-j) for j in range(c+1)];out=[0]*(len(poly)+c)
        for i,x in enumerate(poly):
            for j,y in enumerate(f):out[i+j]+=x*y
        poly=out;den*=w**c
    return F(sum(poly[k:]),den)

def check_summary(s):
    rows=s['rows'];assert len(rows)==s['n'] and sum(r['win'] for r in rows)==s['wins']
    ws=[r['width'] for r in rows];assert ws==s['width_schedule']
    assert sum((F(1,w) for w in ws),F(0))==F(s['chance_expected_exact'])
    assert grouped(ws,s['wins'])==F(s['exact_p_value'])
    for field in ['margin_bits','posterior_gain_bits']:
        values=sorted(r[field] for r in rows);assert abs(statistics.mean(values)-s[field]['mean'])<1e-12
        quant=[]
        for q in [0,.25,.5,.75,1]:
            z=(len(values)-1)*q;i=int(z);quant.append(values[i]+(values[min(i+1,len(values)-1)]-values[i])*(z-i))
        assert all(abs(x-y)<1e-12 for x,y in zip(quant,s[field]['quantiles']))
    w,n=s['wins'],s['n'];lo=0 if w==0 else float(beta.ppf(.025,w,n-w+1));hi=1 if w==n else float(beta.ppf(.975,w+1,n-w))
    assert abs(lo-s['interval95']['lower'])<1e-12 and abs(hi-s['interval95']['upper'])<1e-12

def check_power(p,s):
    assert p['width_schedule']==s['width_schedule']
    secs=s['packet_total_seconds']['mean']/s['tie_rate'];assert abs(secs-p['seconds_per_tie'])<1e-10
    result={}
    for arm in ['plugin','lower']:
        row=p[arm];prob=F(row['p'])
        if row['status']=='NO_FINITE_N_BY_STOCHASTIC_DOMINANCE':assert prob<=min(F(1,w) for w in p['width_schedule'])
        for cert in row.get('prior_n_plateau_certificates',[]):
            value=direct(cert['n'],prob,cert['critical_wins']);assert value<F(4,5)
            assert hashlib.sha256(str(value).encode()).hexdigest()==cert['exact_fraction_sha256']
        m=row.get('minimum')
        if m:
            n,k=m['n'],m['critical_wins'];ws=[p['width_schedule'][i%len(p['width_schedule'])] for i in range(n)]
            assert grouped(ws,k)==F(m['null_tail_at_critical'])<F(1,100)<=grouped(ws,k-1)
            assert direct(n,prob,k)==F(m['power_exact'])>=F(4,5)
            assert abs(n*secs/3600-m['hours'])<1e-9
        result[arm]=dict(status=row['status'],n_star=row['n_star'],earlier_plateaus=len(row.get('prior_n_plateau_certificates',[])))
    return result

def replay():
    clock('independent_replay_before');s=read('STAGE3.json');power=read('POWER.json');checks={}
    for arm in ['fresh','pooled']:check_summary(s[arm]);checks[arm]=check_power(power[arm],s[arm])
    old=json.loads((OLD/'STAGE3.json').read_text());assert s['pooled']['rows'][:8]==old['rows']
    assert s['pooled']['rows'][8:]==s['fresh']['rows']
    pre=read('PRECASE_POWER_PROBABILITIES.json');k=pre['pooled_threshold_wins']
    for prob,row in pre['probabilities'].items():
        assert direct(22,F(prob),k-7)==F(row['conditional_existing_7_of_8_exact'])
        assert direct(30,F(prob),k)==F(row['all30_fresh_exact'])
    n7=json.loads((REPO/'results/language_prior_tiebreak_conditional_n7_20261030/STAGE1.json').read_text())
    assert grouped([r['width'] for r in n7['samples']['POS']['rows']],26)==F(n7['samples']['POS']['exact_p_value'])
    assert direct(40,F(13,20),28)==F(n7['prediction']['power_exact'])
    # Frozen function ASTs and source bytes are independent of path adapters.
    for name in ['sampling547.py','scoring547.py','source_probability.py','source448.py','source_bounds.py','model518.py','language436.py','finalize547.py']:
        assert (ROOT/name).read_bytes()==(OLD/name).read_bytes()
    def node(path,name):return next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
    for name in ['coefficient','physical','grade','params']:
        assert ast.dump(node(ROOT/'base547.py',name))==ast.dump(node(OLD/'base547.py',name))
    save('INDEPENDENT_REPLAY.json',dict(status='PASS',power=checks,grouped_PB=True,direct_integer_power=True,independent_CP=True,independent_linear_quantiles=True,precase_exact_probabilities=True,N7_reproduced=True,science_bytes_and_AST=True,checkpoint=clock('independent_replay_checkpoint')))
    print('Independent grading and power replay PASS',flush=True)

def audit():
    clock('physical_audit_before');witnesses=representatives=equality_reps=0
    for name,pin in read('STAGE2_SEAL.json')['files'].items():assert digest(ROOT/name)==pin
    for c in read('STAGE2_SELECTION.json')['candidates']:
        if not c['complete']:continue
        stem=c['stem'];pkt=read(f'generated/solver/{stem}.input.json');out=read(f'generated/solver/{stem}.output.json');snap=read(f'generated/solver/{stem}.A_snapshot.json');ans=read(f'generated/evaluator/{stem}.answer.json')
        assert set(snap['arms'])=={'A'}
        assert digest(ROOT/f'generated/solver/{stem}.A_snapshot.json')==read('A_SEALS.json')['files'][stem]['output']
        assert physical(ans['key'],ans['plaintext'])==pkt['ciphertext'];witnesses+=1
        for r in out['rows']:
            assert physical(r['key'],split(r['plaintext'],pkt['params']['lengths']))==pkt['ciphertext'];representatives+=1
    for record in read('EQUALITY.json')['rows']:
        stem=record['stem'];tokens=list(map(int,(OLD/f'generated/solver/{stem}.native').read_text().split()));n=tokens.pop(0);ct=[]
        while tokens:
            size=tokens.pop(0);ct.append(tokens[:size]);tokens=tokens[size:]
        for line in (ROOT/f'generated/equality/{stem}.tsv').read_text().splitlines():
            _,text,_,ss,rr,pp=line.split('\t');s=list(map(int,ss.split(',')));r=list(map(int,rr.split(',')));pairs=list(map(int,pp.split(',')));acts=[]
            for a in range(3):
                u=s.copy();x,y=pairs[2*a:2*a+2];u[x],u[y]=u[y],u[x];acts.append(u)
            key=dict(n=n,deck=list(range(n)),F=sorted(r),read=r,S=s,actions=acts,pairs=[[[*pairs[2*a:2*a+2]]] for a in range(3)])
            assert physical(key,split(list(map(int,text)),list(map(len,ct))))==ct;equality_reps+=1
    save('FINAL_AUDIT.json',dict(status='PASS',fresh_planted_witnesses=witnesses,fresh_catalogue_representatives=representatives,equality_coefficient_representative_witnesses=equality_reps,all_seals=True,A_only_selection=True,checkpoint=clock('physical_audit_checkpoint')))
    print('Physical re-encryption audit PASS',flush=True)
if __name__=='__main__':replay();audit()

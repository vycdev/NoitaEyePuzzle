"""Frozen verdict, exact chance/power arithmetic, and actual report finalizer."""
from common import *
from fractions import Fraction as Q
import collections,math,statistics,sys
sys.set_int_max_str_digits(0)
import numpy as np
from scipy.stats import binom

def pb_distribution(widths):
    counts=[1];den=1
    for w in widths:
        nxt=[0]*(len(counts)+1)
        for j,v in enumerate(counts):nxt[j]+=(w-1)*v;nxt[j+1]+=v
        counts=nxt;den*=w
    return counts,den

def pb_tail(widths,wins):
    counts,den=pb_distribution(widths);return Q(sum(counts[wins:]),den)

def binomial_tail(n,p,k):
    if k>n:return Q(0)
    if k<=0:return Q(1)
    if p==0:return Q(0)
    if p==1:return Q(1)
    a,b=p.numerator,p.denominator;c=b-a
    # Exact integer polynomial, choosing the shorter tail.
    if k>n//2:
        term=math.comb(n,k)*a**k*c**(n-k);num=term
        for j in range(k,n):term=term*(n-j)*a//((j+1)*c);num+=term
    else:
        term=c**n;low=term
        for j in range(k-1):term=term*(n-j)*a//((j+1)*c);low+=term
        num=b**n-low
    return Q(num,b**n)

def clopper_pearson(wins,n):
    # Invert exact binomial polynomials at alpha/2, with certified dyadic
    # brackets. These are numerical brackets for the exact CP endpoints.
    def root(k,target):
        lo,hi=Q(0),Q(1)
        for _ in range(56):
            m=(lo+hi)/2
            if binomial_tail(n,m,k)<target:lo=m
            else:hi=m
        return [lo,hi]
    lower=[Q(0),Q(0)] if wins==0 else root(wins,Q(1,40))
    upper=[Q(1),Q(1)] if wins==n else root(wins+1,Q(39,40))
    return dict(method='Exact two-sided Clopper-Pearson 95%, certified 2^-56 endpoint brackets from rational binomial inversion',lower=float(sum(lower)/2),upper=float(sum(upper)/2),lower_bracket=list(map(str,lower)),upper_bracket=list(map(str,upper)),conservative_lower=str(lower[0]))

def minimum_power(widths,p,seconds_per_tie,max_n=4096):
    # Repeat observed widths in generation order. Null is exact rational PB;
    # alternative is a common Bernoulli p as frozen in531. A finite search cap
    # is explicitly reported, never converted into a claim of no finite n*.
    counts=[1];den=1;checks=[];minimum=None
    for n in range(1,max_n+1):
        w=widths[(n-1)%len(widths)];nxt=[0]*(n+1)
        for j,v in enumerate(counts):nxt[j]+=(w-1)*v;nxt[j+1]+=v
        counts=nxt;den*=w
        tail=0;critical=n+1
        for j in range(n,-1,-1):
            tail+=counts[j]
            if 100*tail<den:critical=j
            else:break
        # Numerical scouting cannot decide a boundary; all putative passes
        # and the preceding plateau maximum are checked with exact integers.
        approximate=float(binom.sf(critical-1,n,float(p)))
        if approximate>=.799999999999:
            exact=binomial_tail(n,p,critical)
            if exact>=Q(4,5):
                minimum=dict(n=n,critical_wins=critical,power=float(exact),power_exact=str(exact),null_tail_at_critical=str(Q(sum(counts[critical:]),den)),hours=n*seconds_per_tie/3600);break
        # Save only max power for each critical-count plateau. Since power
        # with fixed k increases in n, this certifies every earlier n.
        if checks and checks[-1]['critical_wins']==critical:checks[-1]=dict(n=n,critical_wins=critical)
        else:checks.append(dict(n=n,critical_wins=critical))
        if p<=min(Q(1,w) for w in widths):
            return dict(n_star=None,status='NO_FINITE_N_BY_STOCHASTIC_DOMINANCE',p=str(p),proof='Each alternative Bernoulli p is at most each null1/w, so every upper-tail test has alternative power below.01.',hours=None)
    certified=[]
    for cell in checks:
        value=binomial_tail(cell['n'],p,cell['critical_wins']);assert value<Q(4,5)
        certified.append(dict(**cell,power=float(value),power_below_four_fifths=True,exact_fraction_sha256=hashlib.sha256(str(value).encode()).hexdigest()))
    return dict(n_star=None if minimum is None else minimum['n'],status='FINITE' if minimum else 'N_STAR_EXCEEDS_EXACT_SEARCH_CAP',p=str(p),search_cap=max_n,minimum=minimum,hours=None if minimum is None else minimum['hours'],prior_n_plateau_certificates=certified)

def decide(d):
    if not d.get('control',False):return 'FAILED_CONTROL'
    if d.get('ties',0)<30 or d.get('incomplete',False):return 'INCOMPLETE'
    p=d['power']['plugin'];feasible=p['n_star'] is not None and p['n_star']<=60 and p['hours']<=8
    if not feasible:return 'PRIOR_TOO_WEAK_N9'
    if Q(d['power']['lower_p'])>Q(d['power']['chance_rate_exact']):return 'POWERED_N9'
    return 'MARGINAL_N9'

def render(d):
    v=decide(d);s=d.get('stage3');p=d.get('power')
    out=['# N9 language-prior calibration — step 547','',f'**Verdict: {v}.** No literal readable text appeared. All plaintexts contain three anonymous vowel/consonant/space classes. Synthetic inputs only; no Eye read, hash or fit.','',
    'Owner/orchestrator Tier 1, lane 2. Start **2026-10-30T06:45:16Z**, hard cap10,800 measured monotonic seconds on the never-sleep Mac. One computational worker and numerical thread pools fixed to1. New artifacts, caches and temporary files are task-local. Shared ledgers/maps/README/AGENTS and other pending files remain untouched.','',
    '## Frozen design and controls','',
    'PROTOCOL.json precedes all new cases. N=9, L=13, nine resets and125characters; step531 source geometry, TC key prior, complete enumerator and exact Fraction A weights. The calibration source is POS: latent backgrounds/motifs/BE tokens drawn from the byte-pinned order5 B2 model, exactly as531\'s fresh POS power calibration. This is the favorable matched-prior calibration, not empirical REAL source validation. The earlier436 oracle-ball design and448 discovery-limited prior-fit design are not repeated.','',
    'Material ties require truth in the exact A maximum set and a tied alternative differing by more than2% under every global naming. Full tie widths include all A-maximal classes. Selection sees A only. Every attempted candidate and discard reason is recorded; A snapshots precede evaluator membership screening. After selection stops, all A and retained B2 outputs are sealed together before grading. This is procedural separation within one process, not OS-enforced blinding.','',
    'The actual finalizer was rehearsed across every verdict and budget/chance boundary, including uniquely B2-best truth and uniquely B2-worst truth fixtures. Two original531 oracle fixture generators were rerun atN9 and checked against an independently written card-position scatter decoder, comparing complete plaintext class sets and integer prior-coefficient counts. The oracle uses logically necessary first/second-card constraints and an inverse action representation; it never uses deck-gather decoding. Any mismatch stops the task as FAILED_CONTROL.','']
    if s:
        out+=['## Calibration results','',f"Complete packets **{s['packets_complete']}**, attempted **{s['packets_attempted']}**; material ties **{s['n']}** ({s['tie_rate']:.6%} per complete packet). Reasons: {s['reason_counts']}. Tie widths: **{s['width_counts']}**.",'',
        '| Metric | N9 POS calibration | N7 POS (531) |','|---|---:|---:|',
        f"| Kept / complete packets | {s['n']}/{s['packets_complete']} | 40/88 |",
        f"| B2 truth wins / chance expectation | {s['wins']}/{s['n']} / {s['chance_expected']:.9g} | 26/40 /19.3333333 |",
        f"| Exact inclusive PB p | {s['p_value']:.9g} | .024520303 |",
        f"| Mean truth−best A-tied rival margin, bits | {s['margin_bits']['mean']:+.9g} | +.645841173 |",
        f"| Mean full-catalogue posterior bits gained/tie | {s['posterior_gain_bits']['mean']:+.9g} | +.219582628 |",'',
        f"Truth-minus-best-A-tied-rival margin min/Q1/median/Q3/max: **{s['margin_bits']['quantiles']} bits**. N7: [-1.38535435,-.221893335,.730647967,1.67298272,2.54686859]. B2 wins require global class-MAP truth; a global choice outside the A tie is a loss. Margins and posterior gains use the unchanged Float64 finite-sum scorer. Exact arithmetic refers to A weights, catalogue enumeration and chance/power polynomials.",'',
        f"p̂ = **{s['p_hat']:.6%}**, exact Clopper–Pearson95% interval **[{s['interval95']['lower']:.6%},{s['interval95']['upper']:.6%}]**. The interval endpoints are enclosed in certified dyadic brackets of width2^-56. Chance rate is {s['chance_rate']:.6%}. Mean complete-packet enumeration wall time {s['packet_seconds']['mean']:.6f}s; end-to-end packet time {s['packet_total_seconds']['mean']:.6f}s. Compute conversion uses the latter and the observed complete-packet tie rate.",'']
    if p:
        out+=['## Exact prospective power','',
        'The prospective width schedule repeats retained widths in original generation order; it is frozen in POWER.json. For each n, the critical win count is the smallest k whose exact rational inclusive Poisson-binomial null tail is strictly below.01. Alternative power is the exact Binomial(n,p) upper tail, using a common p as in531. The smallest passing n is certified by exact checks of every earlier critical-count plateau maximum; monotonicity within each plateau rules out its earlier n. This is a conditional plug-in forecast, not a guarantee on unknown REAL power.','',
        f"At p̂: **n*={p['plugin']['n_star']}**, **hours={p['plugin']['hours']}**, status {p['plugin'].get('status','FIXTURE')}. At the certified conservative CP lower endpoint: **n*={p.get('lower',{}).get('n_star')}**, **hours={p.get('lower',{}).get('hours')}**, status {p.get('lower',{}).get('status','FIXTURE')}.",'',
        'POWERED_N9 requires plug-in n*≤60 and≤8hours, plus the CP lower bound strictly above the observed mean chance rate. MARGINAL_N9 requires the same feasible plug-in forecast with the lower bound at or below chance. Otherwise PRIOR_TOO_WEAK_N9 rests rung(c) for at least5steps. Fewer than30ties forces INCOMPLETE and no statistical verdict, regardless of descriptive power. No sealed POS/NEG/REAL rung is run here; these calibration ties are permanently excluded from rung evidence.','']
    if d.get('blocker'):out+=['**Binding limit:** '+d['blocker'],'']
    out+=['## Receipts and scope','',
    'PROTOCOL.json, STAGE1.json, STAGE2_SELECTION.json, STAGE2_SEAL.json, STAGE3.json, POWER.json, FINAL_AUDIT.json and REPRODUCE.md provide compact receipts. Ignored native catalogues, solver outputs, evaluator answers, models, executables and fixture renderings are hashed in GENERATED_MANIFEST.json. All returned catalogue representatives are checked by independent physical re-encryption. No literal text recovery, new cipher SIGNAL, Tier2 promotion or owner recovery-gate credit follows; the owner98% plus proven-equivalence gate is unchanged.','',
    'No private fixture, historical Eye answer, game/save/login, external research post/contact, installation, other-process intervention, system/power settings or event logs were accessed. Prior files and other clones are read-only. Helper processes finish before closeout.','',
    f"Charged checkpoint: {d.get('clock')}",'',
    'NEXT: '+d.get('next','Complete a larger fresh N9 material-tie calibration under the same frozen source and solver before considering any sealed rung.'),'']
    return '\n'.join(out)

def finalize(d,fixture=None):
    report=render(d);v=decide(d)
    if fixture:save(f'generated/finalizer_fixtures/{fixture}.json',dict(verdict=v,report=report))
    else:
        (REPO/'notes/LANGUAGE_PRIOR_N9_CALIBRATION_20261030.md').write_text(report)
        save('VERDICT.json',dict(verdict=v,next=d['next'],checkpoint=d['clock']))
        p=d.get('power',{}).get('plugin',{});s=d.get('stage3',{})
        pending=f"| Step547 / Tier1 | Does the frozen B2 prior gain enough on N9 material A ties for an affordable sealed rung? | Fresh complete N9,L13 POS catalogues; exact Fraction A and1/w chance/power. | {v}; {s.get('n')}ties/{s.get('packets_complete')}complete packets; {s.get('wins')}B2wins; n*={p.get('n_star')}, hours={p.get('hours')}. | [Report](../LANGUAGE_PRIOR_N9_CALIBRATION_20261030.md); calibration only, no Eye access or owner-gate credit. |\n\nWe measured how often the exact N9 baseline leaves materially different synthetic texts tied, then tested the frozen language prior on those ties after sealing outputs. The verdict is {v}; no literal readable text appeared, and no sealed rung was run.\n"
        target=REPO/'notes/pending/step547_IDEAS_ROWS.md';target.parent.mkdir(exist_ok=True);target.write_text(pending)
    return v

def metric_rows(rows,truth):
    maximum=max(Q(r['A_weight']) for r in rows);top=[r for r in rows if Q(r['A_weight'])==maximum]
    tr=next(r for r in rows if r['plaintext']==truth);best=max(r['B2_log2'] for r in rows if r['B2_log2'] is not None)
    chosen=next(r for r in rows if r['B2_log2']==best)
    return dict(width=len(top),win=chosen is tr,margin_bits=tr['B2_log2']-max(r['B2_log2'] for r in top if r is not tr))

def rehearse():
    good=dict(control=True,ties=30,power=dict(plugin=dict(n_star=60,hours=8),lower_p='51/100',chance_rate_exact='1/2'))
    cases={'POWERED_N9':good,'MARGINAL_N9':dict(good,power=dict(good['power'],lower_p='1/2')),'PRIOR_TOO_WEAK_N9':dict(good,power=dict(good['power'],plugin=dict(n_star=61,hours=8))), 'FAILED_CONTROL':dict(good,control=False),'INCOMPLETE':dict(good,ties=29),'HOURS_OVER':dict(good,power=dict(good['power'],plugin=dict(n_star=60,hours=8.000001))),'NO_FINITE_N':dict(good,power=dict(good['power'],plugin=dict(n_star=None,hours=None)))}
    outcomes={}
    for name,d in cases.items():
        expected='PRIOR_TOO_WEAK_N9' if name in ('HOURS_OVER','NO_FINITE_N') else name
        outcomes[name]=finalize(d,name);assert outcomes[name]==expected
    for name,logs,win in [('GUARANTEED_WIN',[0.,-1.],True),('GUARANTEED_LOSS',[-1.,0.],False)]:
        rows=[dict(plaintext=[0,0,1],A_weight='1',B2_log2=logs[0]),dict(plaintext=[0,1,1],A_weight='1',B2_log2=logs[1])]
        m=metric_rows(rows,rows[0]['plaintext']);assert m['win']==win and (m['margin_bits']>0)==win
        d=dict(good,fixture_metric=m);outcomes[name]=finalize(d,name)
        save(f'generated/finalizer_fixtures/{name}_scores.json',dict(rows=rows,truth=rows[0]['plaintext'],metric=m,truth_uniquely_B2_best=win))
    assert pb_tail([2,3],1)==Q(2,3)
    for n in range(1,12):
        for k in range(n+2):assert abs(float(binomial_tail(n,Q(2,3),k))-float(binom.sf(k-1,n,2/3)))<1e-12
    cp=clopper_pearson(26,40);assert cp['lower']<.65<cp['upper']
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',actual_finalizer=True,fixtures=outcomes,guaranteed_win_and_loss=True,checkpoint=clock('stage1_rehearsal_checkpoint')))

"""Frozen selection, exact paired test and empirical-pair capability."""
from common import *
import stats
from scipy.stats import beta,binom
import numpy as np

def score(q):
    s=stats.score(q);s.update(mechanism=q['mechanism'],source_level=q['source_level'],copy=q['copy'],source_hash=q['source_hash'],base_key_hash=q['base_key_hash']);return s

def cell(ss):
    z=stats.cell(ss);z['copy']={k:dist([s['copy'][k] for s in ss]) for k in ['fraction','source_union_fraction','copied_tokens','optional_events','events','attempted_event_tokens']};return z

def cells(ss,control=False):
    return {a:cell([s for s in ss if s['id']==a and s['control']==control]) for a in CELLS if any(s['id']==a and s['control']==control for s in ss)}

def selection(cc):
    failures={a:([k+' floor '+str(z['card']['structure'][k]['hits'][0])+'/32' for k in THRESHOLDS if z['card']['structure'][k]['hits'][0]<4]+(['adjacent doubles'] if z['card']['doubles'] else [])+(['S2 interval excludes66'] if not z['S2']['inside'] else [])) for a,z in cc.items()}
    eligible=[a for a in CELLS if a in cc and not failures[a]]
    selected=min(eligible,key=lambda a:(-cc[a]['counts']['onset_corner'],abs(cc[a]['E8']['median']-.227),CELLS.index(a))) if eligible else None
    return dict(eligible=eligible,selected=selected,constraint_failures=failures)

def pilot(ss):
    cc=cells(ss);return dict(status='COMPLETE',cells=cc,controls=cells(ss,True),**selection(cc))

def mcnemar_pairs(ss,selected,control=False):
    by={(s['id'],s['trial']):s for s in ss if s['control']==control};trials=sorted(t for a,t in by if a==selected)
    # orientation: index 2*selected_onset + reference_onset.
    tab=[0]*4
    for t in trials:tab[2*int(by[selected,t]['onset_corner'])+int(by['TB3-S0',t]['onset_corner'])]+=1
    return mcnemar_table(tab)

def mcnemar_table(tab):
    both_no,loss,win,both_yes=map(int,tab);m=win+loss;num=sum(math.comb(m,j) for j in range(win,m+1));den=2**m
    return dict(table=list(map(int,tab)),table_order=['neither','reference_only','selected_only','both'],n=sum(tab),selected_onsets=win+both_yes,reference_onsets=loss+both_yes,wins=win,losses=loss,discordant=m,numerator=num,denominator=den,p=num/den,attainable_conditional_floor=1/den,attainable_n_floor=2.**(-sum(tab)),test='exact one-sided McNemar inclusive binomial upper tail; concordant pairs omitted')

def power_from_table(tab,n=128,B=2000,seed=229900000):
    prob=np.array(tab,dtype=float)/sum(tab);r=np.random.default_rng(seed);draws=r.multinomial(n,prob,size=B)
    # Every draw goes through the production integer exact test.
    hits=sum(mcnemar_table(t)['p']<.01 for t in draws);lo=float(beta.ppf(.05,hits,B-hits+1)) if hits else 0.
    return dict(n=n,simulations=B,seed=seed,pilot_table=list(tab),probabilities=prob.tolist(),detections=hits,estimated_power=hits/B,lower_one_sided95=lo,pass_capability=lo>=.80,attainable_n_floor=2.**(-n),test_rule='strict p<.01; exact inclusive McNemar through actual test',scope='Empirical paired-table bootstrap conditional on pilot; does not account for pilot uncertainty')

def exact_empirical_power(tab,n):
    _,loss,win,_=tab;d=(loss+win)/sum(tab)
    if not d:return 0.
    p=win/(win+loss);m=np.arange(1,n+1)
    k=binom.isf(.01,m,.5).astype(int)+1
    return float(np.sum(binom.pmf(m,n,d)*binom.sf(k-1,m,p)))

def needed_n(tab):
    if tab[2]<=tab[1]:return dict(n=None,reason='No finite n reaches .80 under a nonpositive pilot onset advantage',pilot_bootstrap_only=True)
    # MC lower bound requires more than nominal .80; target exact empirical .82.
    n=128
    while n<=4096 and exact_empirical_power(tab,n)<.82:n+=16
    return dict(n=n if n<=4096 else None,exact_empirical_power=exact_empirical_power(tab,n) if n<=4096 else None,search='multiples of16, n>=128, first exact empirical power>=.82, cap4096',pilot_bootstrap_only=True)

def verdict(test,cc,selected):
    if test['p']>=.01:return 'NONE'
    if not cc[selected]['card_v3']:return 'SHIFT ONLY'
    return 'JOINT-CORNER ENCODER' if cc[selected]['counts']['onset_corner']>=20 else 'NONE'

def main(ss,selected):
    cc=cells(ss);test=mcnemar_pairs(ss,selected);return dict(status='COMPLETE',selected=selected,cells=cc,controls=cells(ss,True),mcnemar=test,control_mcnemar=mcnemar_pairs(ss,selected,True),verdict=verdict(test,cc,selected))

def route(pilot,capability=None,main_result=None):
    if pilot['selected'] is None:return dict(verdict='NONE',stop='PILOT ELIGIBILITY STOP',main_status='NOT_RUN binding pilot stop')
    if capability is None:return dict(verdict='PENDING',stop=None,main_status='PENDING capability')
    if not capability['pass_capability']:return dict(verdict='NONE',stop='CAPABILITY STOP',main_status='NOT_RUN binding power stop')
    if main_result is None:return dict(verdict='PENDING',stop=None,main_status='AUTHORIZED')
    return dict(verdict=main_result['verdict'],stop=None,main_status=main_result['status'])

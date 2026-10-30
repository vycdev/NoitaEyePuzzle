"""Planning only: real classify(), exact paired boundaries independently rehearsed."""
from common705 import *
import analysis705 as A
import numpy as np
from scipy.stats import binom
clock('instrument_before')
rng=np.random.default_rng(705090000)
def simulate(n,rate,reps=10000):
    successes=0;instrument=0
    for rep in range(reps):
        pks=[];pns=[];above=[];E=KE=0;nc=0
        for language in range(2):
            # Independent within-block corner scenario, explicit declared prior.
            # Null subset is first128, not an independent full-size comparator.
            ar=rng.random(n//2)<rate;kr=rng.random(n//2)<.03;nr=rng.random(128)<.03
            pk=A.paired(ar,kr);pn=A.paired(ar[:128],nr);pks.append(pk);pns.append(pn);above.append(pk['wins']>pk['losses'] and pk['p']<.01 and pn['wins']>pn['losses'] and pn['p']<.01)
            E+=int(np.sum(ar&(rng.random(n//2)<(.008/rate))));KE+=int(np.sum(kr&(rng.random(n//2)<(.0013/.03))));nc+=int(nr.sum())
        w=sum(x['wins'] for x in pks);l=sum(x['losses'] for x in pks);wn=sum(x['wins'] for x in pns);ln=sum(x['losses'] for x in pns)
        kp=float(binom.sf(w-1,w+l,.5)) if w+l else 1.;np_=float(binom.sf(wn-1,wn+ln,.5)) if wn+ln else 1.
        m=dict(null_corners=nc,above_null=wn>ln,null_p=np_,above_K0=w>l,K0_p=kp,both_languages=all(above),medianJ_gate=True,band=True,rise=True,E_gate=E>=3 and E>=KE)
        v=A.classify(m);successes+=v=='CODED_CANDIDATE';instrument+=m['above_K0'] and m['K0_p']<.01
    return dict(n=n,reps=reps,rate_arm=rate,rate_K0=.03,rate_null=.03,whole_candidate_successes=successes,whole_candidate_power=successes/reps,instrument_successes=instrument,instrument_power=instrument/reps,exact95=cp(successes,reps),scope='Specified independent corner scenario; nuisance median/rise/band fixed favourable. Nested E within corners. Not universal power over all sources.')
# The positive reference checks the C5 test through the actual real finalizer.
inst=simulate(2048,.18,1000);assert inst['instrument_power']>=.8
save('INSTRUMENT.json',dict(status='PASS',reference='R_6_3 planning C5=.18 vsK0=.03',simulation=inst,finalizer='analysis705.classify',boundary_controls=pin(D/'FINALIZER_CONTROLS.json')))
selection=load(D/'SELECTION.json')
if not selection['kept']:
    save('POWER.json',dict(status='NOT_REQUIRED_ALL_KILLED',instrument=pin(D/'INSTRUMENT.json')));save('MAIN_STATUS.json',dict(status='NOT_RUN_RULE_STOP',n=0,reason='All coded pilot arms killed; no power cohort required.'))
else:
    pil=load(D/'PILOT_CHECKPOINT.json');per=(pil['generation_seconds']+pil['scoring_seconds'])/128
    components={str(n):dict(generation_and_scoring=per*n*(len(selection['kept'])+1)/(len(selection['kills'])+2),nulls=per*256,validation=1200) for n in (2048,1024,512)}
    left=clock('main_plan');fitting=[n for n in (2048,1024,512) if 2*sum(components[str(n)].values())<left]
    if not fitting:raise TimeoutError('External four-hour cap: cannot fit minimum512 plus delivery reserve')
    n=fitting[0];power=simulate(n,.14);save('POWER.json',dict(status='POWERED' if power['whole_candidate_power']>=.8 else 'UNPOWERED_COHORT',simulation=power,forecast_components=components,doubled=True,selected_n=n));save('MAIN_STATUS.json',dict(status='PLANNED',n=n,arms=selection['kept']))
clock('instrument_checkpoint')

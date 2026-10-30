"""Additional pre-collection score-to-power fixtures; no model changes."""
from finalize547 import *
from scipy.stats import binom,beta

def main():
    clock('additional_controls_before');outcomes={}
    for name,logs,expected in [('GUARANTEED_WIN',[0.,-1.],'POWERED_N9'),('GUARANTEED_LOSS',[-1.,0.],'PRIOR_TOO_WEAK_N9')]:
        rows=[dict(plaintext=[0,0,1],A_weight='1',B2_log2=logs[0]),dict(plaintext=[0,1,1],A_weight='1',B2_log2=logs[1])]
        metric=metric_rows(rows,rows[0]['plaintext']);wins=30*metric['win'];p=Q(wins,30);cp=clopper_pearson(wins,30)
        power=dict(plugin=minimum_power([2]*30,p,180),lower=minimum_power([2]*30,Q(cp['conservative_lower']),180),lower_p=cp['conservative_lower'],chance_rate_exact='1/2')
        got=finalize(dict(control=True,ties=30,power=power),'SCORE_TO_POWER_'+name);assert got==expected
        outcomes[name]=dict(metric=metric,wins=wins,trials=30,p_hat=str(p),interval95=cp,power=power,verdict=got)
    checks=0
    for n in (1,7,30,40,61):
        for k in range(n+2):
            for p in (Q(0),Q(1),Q(1,3),Q(13,20)):
                assert abs(float(binomial_tail(n,p,k))-float(binom.sf(k-1,n,float(p))))<1e-12;checks+=1
    save('SCORE_TO_POWER_CONTROLS.json',dict(status='PASS',actual_finalizer=True,fixtures=outcomes,independent_binomial_checks=checks,checkpoint=clock('additional_controls_checkpoint')))
    print('Score-to-power controls PASS',flush=True)
if __name__=='__main__':main()

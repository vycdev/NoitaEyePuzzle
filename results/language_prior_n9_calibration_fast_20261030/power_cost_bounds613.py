"""Unit conversion for finite and censored frozen power results."""
from common import *

def main():
    power=read('POWER.json');out={}
    for cohort in ['fresh','pooled']:
        p=power[cohort];out[cohort]={}
        for arm in ['plugin','lower']:
            v=p[arm];row=dict(status=v['status'],n_star=v['n_star'],hours=v['hours'])
            if v['status']=='N_STAR_EXCEEDS_EXACT_SEARCH_CAP':
                row.update(n_star_strictly_greater_than=v['search_cap'],hours_strictly_greater_than=v['search_cap']*p['seconds_per_tie']/3600)
            elif v['status']=='NO_FINITE_N_BY_STOCHASTIC_DOMINANCE':row['no_finite_budget']=True
            out[cohort][arm]=row
    save('POWER_COST_BOUNDS.json',dict(method='Unit conversion only; no change to frozen n* search or verdict',cohorts=out,checkpoint=clock('power_cost_bound_checkpoint')))
if __name__=='__main__':main()

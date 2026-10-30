"""Frozen step613 decisions and renderer; exact547 power arithmetic is unchanged."""
from finalize547 import pb_distribution,pb_tail,binomial_tail,clopper_pearson,minimum_power
from common import *
from fractions import Fraction as Q
ROW_ORDER=('verdict','fresh_packets','fresh_ties','pooled_ties','wins','chance','p_hat','interval','margin','n_star','hours','blocker','next')

def decide(d):
    if not d.get('control',False):return 'FAILED_CONTROL'
    if d.get('stop') in ('UNPOWERED','NO_SPEEDUP'):return d['stop']
    if d.get('ties',0)<30:return 'INCOMPLETE'
    p=d['power']['plugin'];feasible=p['n_star'] is not None and p['n_star']<=60 and p['hours']<=8
    if not feasible:return 'PRIOR_TOO_WEAK_N9'
    if Q(d['power']['lower_p'])>Q(d['power']['chance_rate_exact']):return 'POWERED_N9'
    return 'MARGINAL_N9'

def render(d):
    values=dict(d.get('display',{}),verdict=decide(d))
    return '\n'.join(f'{key}: {values.get(key,"unavailable")}' for key in ROW_ORDER)+'\n'

def finalize(d,fixture=None):
    value=dict(verdict=decide(d),rendered=render(d))
    if fixture:save('generated/finalizer_fixtures/'+fixture+'.json',value)
    else:save('VERDICT.json',dict(value,decision_input=d,checkpoint=clock('finalizer_checkpoint')))
    return value['verdict']

def rehearse():
    good=dict(control=True,ties=30,power=dict(plugin=dict(n_star=60,hours=8),lower_p='51/100',chance_rate_exact='1/2'))
    cases={'POWERED_N9':good,'MARGINAL_N9':dict(good,power=dict(good['power'],lower_p='1/2')),'PRIOR_TOO_WEAK_N9':dict(good,power=dict(good['power'],plugin=dict(n_star=61,hours=8))),'INCOMPLETE':dict(good,ties=29),'FAILED_CONTROL':dict(good,control=False),'NO_SPEEDUP':dict(good,stop='NO_SPEEDUP'),'UNPOWERED':dict(good,stop='UNPOWERED'),'HOURS_OVER':dict(good,power=dict(good['power'],plugin=dict(n_star=60,hours=8.000001))),'NO_FINITE':dict(good,power=dict(good['power'],plugin=dict(n_star=None,hours=None))),'FAILED_PRECEDENCE':dict(good,control=False,stop='NO_SPEEDUP'),'INCOMPLETE_PRECEDENCE':dict(good,ties=29,power=dict(good['power'],plugin=dict(n_star=100,hours=20)))}
    got={}
    for name,d in cases.items():
        expected={'HOURS_OVER':'PRIOR_TOO_WEAK_N9','NO_FINITE':'PRIOR_TOO_WEAK_N9','FAILED_PRECEDENCE':'FAILED_CONTROL','INCOMPLETE_PRECEDENCE':'INCOMPLETE'}.get(name,name)
        got[name]=finalize(d,name);assert got[name]==expected
        assert [line.split(':',1)[0] for line in render(d).splitlines()]==list(ROW_ORDER)
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',actual_finalizer=True,fixtures=got,row_order=list(ROW_ORDER),repair_budget_used=0,checkpoint=clock('freeze_rehearsal_checkpoint')))

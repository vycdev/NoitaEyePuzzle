"""Populate the frozen renderer from graded compact receipts; no decision change."""
from finalize613 import *

def main():
    clock('renderer_completion_before');old=read('VERDICT.json');s=read('STAGE3.json');p=s['pooled'];power=read('POWER.json')['pooled'];pl=power['plugin'];nxt=read('NEXT.json')['task']
    decision=dict(control=True,ties=p['n'],power=dict(plugin=dict(n_star=pl['n_star'],hours=pl['hours']),lower_p=power['lower_p'],chance_rate_exact=power['chance_rate_exact']))
    assert decide(decision)==old['verdict']
    display=dict(fresh_packets=s['fresh']['packets_complete'],fresh_ties=s['fresh']['n'],pooled_ties=p['n'],wins=f'{p["wins"]}/{p["n"]}',chance=p['chance_expected_exact'],p_hat=p['p_hat_exact'],interval=[p['interval95']['lower'],p['interval95']['upper']],margin=p['margin_bits']['mean'],n_star=pl['n_star'],hours=pl['hours'],blocker='none' if old['verdict']=='POWERED_N9' else 'Frozen resource/uncertainty rule; rest rung(c)>=5Solsteps; no third calibration',next=nxt)
    save('generated/verdict_first_emission.json',old)
    decision['display']=display;v=finalize(decision)
    assert v==old['verdict'] and [line.split(':',1)[0] for line in render(decision).splitlines()]==list(ROW_ORDER)
    save('RENDER_COMPLETION.json',dict(status='PASS',verdict_unchanged=v,scientific_values_from='STAGE3.json and POWER.json',frozen_row_order=list(ROW_ORDER),renderer_code_unchanged=True,repair_budget_used=0,checkpoint=clock('renderer_completion_checkpoint')))
if __name__=='__main__':main()

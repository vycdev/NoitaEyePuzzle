"""Independent literal-bound arithmetic; no physical selector/observer imports."""
import json
from pathlib import Path
from copy import deepcopy
from domain854 import catalogue,census

ROOT=Path(__file__).resolve().parent

def forecast(plan,spent=None):
    # Re-derive every tiny size directly from literal loop declarations, without
    # using the expansion's census to justify the scalar total.
    tiny_rows=sum(n*(1+(a+b)+(a+b)**2) for n,a,b in ((4,2,2),(5,2,2),(6,3,3),(6,2,3)))
    assert tiny_rows==633
    rows=catalogue(); c=census(rows)
    assert (c['base'],c['rows'],c['bodies'],c['events'],c['empty'])==(648,660,672,1862,30)
    assert len(plan['actual_catalogues'])==6 and len(set(plan['actual_catalogues']))==6
    assert plan['unused_spares']==8, 'eight ADDITIONAL spares omitted'
    assert plan['main_count']==2 and plan['main_multiplier']==2
    assert plan['preparation_passes']==12, 'preparation duplicate/omission'
    assert plan['phases_per_body']==10
    E=c['epsilon_events']; S=c['sum_N']; P=c['pairs']; phases=plan['phases_per_body']
    cat=dict(occ=phases*E,coordinates=phases*(16*E+4*S)+8*P,
      transitions=phases*c['events'],bin_incidences=2*phases*S,pairs=2*P,
      row_visits=plan['catalogue_row_factor']*c['rows'],
      parser_bytes=plan['catalogue_report_bytes'],cpu=plan['catalogue_cpu'])
    prep=deepcopy(plan['preparation']); k=plan['preparation_passes']
    prep.update(occ=k*E,coordinates=k*(16*E+4*S),transitions=k*c['events'],
                bin_incidences=2*k*S,row_visits=k*c['rows'])
    # Six actual plus eight additional spares = 14. Stronger after pilot:
    # four spent + TWICE both remaining (4) + eight untouched = 16.
    joint=6+plan['unused_spares']
    strong=4+plan['main_multiplier']*plan['main_count']+plan['unused_spares']
    assert (joint,strong)==(14,16)
    fixed={key:prep[key]+plan['control_provision'][key]+plan['delivery_provision'][key]
           for key in cat}
    fixed['cpu']+=plan['controller_cpu']
    full={key:strong*cat[key]+fixed[key] for key in cat}
    checks={key:full[key]<=plan['ceilings'][key] for key in full}
    # Postpilot uses ACTUAL spent components, but reserves full setup allowance
    # again. No observed-cost substitution rescues an originally failed bound.
    post=None
    if spent is not None:
        post={key:spent.get(key,0)+12*cat[key]+fixed[key] for key in cat}
        checks.update({'post_'+key:post[key]<=plan['ceilings'][key] for key in cat})
    return dict(census=c,catalogue=cat,preparation=prep,joint_equivalents=joint,
      strong_equivalents=strong,forecast=full,postpilot=post,checks=checks,
      pass_all=all(checks.values()))

def run(spent=None):
    plan=json.loads((ROOT/'PLAN854.json').read_text())
    result=forecast(plan,spent)
    faults={}
    for kind in ('omit_reserves','duplicate_preparation'):
        p=deepcopy(plan)
        if kind=='omit_reserves': p['unused_spares']=0
        else: p['preparation_passes']*=2
        try:
            forecast(p); faults[kind]=False
        except AssertionError as e: faults[kind]=str(e)
    result['checker_faults']=faults
    result['pass_all'] &= all(faults.values())
    return result

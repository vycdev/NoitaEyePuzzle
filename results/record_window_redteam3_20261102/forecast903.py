from runtime903 import *
from scipy.stats import binom
import numpy as np
ALLOC={'U1':{'HDR_I':8192,'DRF_I':4096,'HDR_K':2048},'U2':{'HDR_I':4096,'HDR_K':2048}}
def probabilities(n,mp,jp,machine):
    # Integrate the random MAPW floor. Joint is a subset of MAPW.
    m=np.arange(n+1);weight=binom.pmf(m,n,mp)
    f=np.maximum(.02,.5*m/n*({'I_ARC':168,'K_N1':135}[machine]/512))
    hold=np.maximum(7,np.ceil(n*f-1e-12)).astype(int)
    # CP upper < f iff binom.cdf(j,n,f)<.025. Handle equality explicitly.
    fail=binom.ppf(.025,n,f).astype(int)
    fail-=binom.cdf(fail,n,f)>=.025
    fail=np.maximum(fail,6) # paired p>=.01 for <=6 wins against a zero null.
    ph=float(np.dot(weight,binom.sf(hold-1,m,jp/mp)))
    pf=float(np.dot(weight,binom.cdf(fail,m,jp/mp)))
    return dict(HOLDS=ph,FAILS=pf,UNRESOLVED=max(0.,1-ph-pf))
def run():
    clock('FORECAST_BEFORE');t=time.monotonic()
    assert json.loads((P/'AGREEMENT_EN.json').read_text())['passed']
    assert json.loads((P/'CONTROLS.json').read_text())['passed']
    ag=json.loads((P/'AGREEMENT_EN.json').read_text());old=json.loads((ROOT/'results/record_window_20261102/CONFIRM.json').read_text());cells={}
    for book,cols in ALLOC.items():
        for cell,n in cols.items():
            machine='K_N1' if cell=='HDR_K' else 'I_ARC'
            ref={'HDR_I':'RW_HEADER_W9_H32__I_ARC','HDR_K':'RW_HEADER_W12_H24__K_N1','DRF_I':'RW_DRIFT_W12_q85__I_ARC'}[cell]
            z=old['untouched']['groups'][ref];jp=z['events']['joint_map_late']/z['n'];mp=z['events']['MAPW']/z['n']
            forecasts={'894_untouched':dict(MAPW_rate=mp,joint_rate=jp,expected_joint=n*jp,expected_floor=floor(z['events']['MAPW'],z['n'],machine),verdict_probability=probabilities(n,mp,jp,machine))}
            if cell in ag['cells']:
                a=ag['cells'][cell]['measurements']['parent'];mp=a['events']['MAPW']/a['n'];jp=a['joint_rate']
                forecasts['903_English_study']=dict(MAPW_rate=mp,joint_rate=jp,expected_joint=n*jp,expected_floor=a['floor'],verdict_probability=probabilities(n,mp,jp,machine))
            else:forecasts['903_English_study']=dict(status='NO_STAGE1_DRF_CELL',reason='No extra agreement encryption authorized; 894 untouched alternative is predeclared drift forecast')
            cells[book+'/'+cell]=dict(n=n,machine=machine,forecasts=forecasts)
    drift=cells['U1/DRF_I']['forecasts']['894_untouched']['verdict_probability']['FAILS']
    assert drift>=.8,drift
    save('FORECAST.json',dict(scope_line=SCOPE,before_any_untouched_encryption=True,allocations=ALLOC,cells=cells,drift_FAILS_power=drift,requested_rounded_drift_rate=.0137,rounded_drift_FAILS_power=probabilities(4096,109/1024,.0137,'I_ARC')['FAILS'],null_assumption='zero paired null joint events, as in English agreement; probabilities integrate binomial MAPW and conditional joint, not source-book uncertainty',book_transfer='894 untouched is Newton U1 only; U2 forecast explicitly transfers U1 rates. Study forecast transfers English study rates to each book. No claim of author/book population power.',sample_cuts=[],power_lost_to_cuts=0))
    charge('forecast',t);clock('STAGE3_FORECAST_CHECKPOINT',drift_FAILS_power=drift)
if __name__=='__main__':run()

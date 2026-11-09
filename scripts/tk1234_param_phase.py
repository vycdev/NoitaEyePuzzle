"""Final synthetic algorithm change; run only through the exclusive dispatcher."""
from tk1234_common import *
def run():
    from tk1234_build_param import build
    from tk1234_oracle import native
    from tk1234_open import partial_probe,panel
    from tk1234_report import report
    clock('parameter_phase',True);build();options=dict(engine_binary='generated/tk1234/nativeparam',engine_source='scripts/tk1234_nativeparam.cpp')
    native('parameters','native',**options)
    partial_probe('100',42,120,engine='native',transport=True,q_prior=True,**options)
    left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds();cap=min(600,int((left-1260)/2))
    if cap>=60:panel('100',34,engine='native',cap=cap,transport=True,q_prior=True,**options)
    else:dump('PARAM_PANEL_TIME_LIMIT1234',dict(utc=utc(),remaining=left,needed='two full panel waves plus1260seconds closeout',no_missing_implementation=True))
    report('open34_complete');checkpoint('open34 lazy action parameter branching and fresh panel')
if __name__=='__main__':run()

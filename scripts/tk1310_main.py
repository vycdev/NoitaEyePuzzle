"""Prospective disjoint main seed namespace; frozen pipeline unchanged.

The original plan's main P seed overlapped a pilot T seed (the main/base
difference equalled the source offset). No main plants used that range.
This wrapper corrects inputs before sampling and preserves the pilot pins.
"""
from tk1310_calibrate import *
import inspect

def run():
    clock('stage3_namespace_audit_before');pilot=read(R/'PILOT.json')
    assert pilot['gate_passed'],'MANDATORY_PILOT_STOP'
    n=pilot['planned_main_per_source'];old=[];new=[]
    for index in range(5):
        for lang,model in itertools.product(('en','fi'),('P','T')):
            old.append(1310010000000+(lang=='fi')*10**8+(model=='T')*10**7+index)
    for index in range(n):
        for lang,model in itertools.product(('en','fi'),('P','T')):
            new.append(1311000000000+(lang=='fi')*10**8+(model=='T')*10**7+index)
    assert len(set(new))==len(new) and not set(old)&set(new)
    assert not (G/'main.jsonl').exists()
    dump('MAIN_PLAN',dict(frozen_before_main=True,pipeline=pin(R/'PROTOCOL.json'),runner=pin(Path(__file__)),
                         prospective_seed_correction='Original unused mainP overlapped pilotT. Keep pilot/code pins; change only unsampled main seed base to1311000000000.',
                         source_seed_base=1311000000000,per_source_arm=n,plants=n*12,
                         source_keys_disjoint_from_pilot=True,seed_list_sha256=sha(new),
                         no_prior_receipt_regrading=True))
    source=inspect.getsource(campaign).replace('1310020000000','1311000000000')
    ns=dict(globals());exec(compile(source,'tk1310_main_disjoint','exec'),ns)
    ns['campaign']('main')

if __name__=='__main__':run()

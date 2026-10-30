from run710 import *
clock('stage5_before');checkseal('MAIN_FREEZE.json');sel=load(D/'SELECTION.json');a=load(D/'ALLOCATION.json');assert sel['status']=='SELECTED' and 2048<=a['n']<=8192 and a['null_n']==512
seal('MAIN_LAUNCH_SEAL.json');rs=generate('main',710200000,a['chosen'],a['n'],a['null_n'],False)
status=None if a['power']=='POWERED' else 'UNPOWERED_COHORT'
z,v=write_tables(rs,a['chosen'],status=status,kills=sel['kills'],instrument=sel['instrument_gate'])
save('MAIN_STATUS.json',dict(status='COMPLETE',n=a['n'],null_n=a['null_n'],power=a['power'],packets=len(rs),chosen=a['chosen'],paired_complete=True))
save('VERDICT.json',v);(D/'VERDICT.md').write_text(markdown(v));seal('RESEARCH_SEAL.json');clock('stage5_checkpoint');print(json.dumps(v,indent=2))

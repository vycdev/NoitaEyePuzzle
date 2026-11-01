print('787_DELIVERY_CLOSE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common787 import *
workers={str(i):read(G/f'worker{i}.watch.json')for i in [0,1]};assert all(v['exit']==0 and not v['capped']and not v['stalled']for v in workers.values())
write(D/'WORKER_CLOSEOUT.json',dict(utc=utc(),workers=workers,all_own_persistent_helpers_stopped=True,process_inspection='Own watcher receipts and session exits only; no ps.'))
write(D/'DELIVERY_CHECKS.json',dict(utc=utc(),start=START,elapsed_awake_s=elapsed(),hard_cap_s=14400,validation=read(D/'VALIDATION.json')['passed'],empty_rebuild=read(D/'EMPTY_REBUILD.json')['passed'],research_map=read(D/'DELIVERY_MAP_CHECK.json'),artifact_budget=read(D/'DELIVERY_BUDGET_CHECK.json'),pending_fold=read(D/'PENDING_FOLD.json'),all_workers_stopped=True,git='Science commit9ee001b9; final ledger/check receipts commit and push follow this receipt.',raw_eye_read=False,unknown_key_fit=False,recovery_gate_credit=0,score_change_applied=False))
checkpoint('delivery_close')

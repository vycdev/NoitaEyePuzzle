print('788_INIT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import importlib,common788
importlib.reload(common788)
from common788 import *
checkpoint('stage0_before')
write(D/'START.json',dict(start_utc=START,cap_awake_s=14400,delivery_reserve_s=1500,workers=2,namespace=788000000,raw_Eye_read=False))
for n in ['independent784_repaired.dylib','slow777.dylib','physical_fast777.dylib']:
 p=G/n
 if not p.exists():p.symlink_to(PAST/'generated'/n)
from adapter788 import *
paths=list(read(PAST/'INPUT_PINS.json')['code'])+['results/arc_family_20261031/'+n for n in ['adapter787.py','cohort787.py','tables787.py','decision787.py','legality787.py','EXACT_GAP2_KERNEL.json','TIED_BIN4_PART0.json','TIED_BIN4_PART1.json','DESCRIPTION_BITS.json']]+['results/marathon42_20261031/'+n for n in ['source781.cjs','independent_source781.py','CATALOG.json']]
write(D/'INPUT_PINS.json',dict(code={p:dict(sha256=filehash(ROOT/p),bytes=(ROOT/p).stat().st_size)for p in paths},eye_receipts=read(PAST/'INPUT_PINS.json')['eye_receipts'],Eye_b_authorized=110.904,old_bulk='787 generated streamed read-only; native780 libraries from lane2 read-only',forbidden_running_steps='785 and786 not read'))
write(D/'REPAIRS.json',dict(precohort=[dict(event='NO_VALUE_PRECHECK',details='Initial uniform bank rejection sampler was inefficient; its two own numerical jobs were stopped before any packet, replaced by exact uniform positive-gap composition. First version preserved in generated/rebuild788_prose_first.py.',values=0),dict(event='PROSE_REBUILD_CORRECTION',details='First independent implementation used P[S[p]]. Owner prose says swaps on identities then S, hence S[P[p]], agreeing with787. Corrected before rehearsal. No owner words were short.',values=0),dict(event='PROCESS_STOP_ATTEMPT',details='Own-marker pkill request failed because sysmond process-list service unavailable; no process was signalled by it and ps was never called. Own heartbeat I/O failure ended only the two precheck children; replacement jobs succeeded.',values=0)],logic_repairs=0,no_value_repairs=0,formatting_repairs=0,bookkeeping=[]))
write(D/'PROTOCOL.json',dict(primary=PRIMARY,null_parents=NULL_PARENTS,report_only=REPORT,n=4096,null_n=1024,report_n=1024,pilot_n=256,pilot_null_n=64,rehearsal_n=8,stage_minutes=[15,25,25,15,100,20,25],posthoc=['short sizes copied from I_ARC/TW','K0A texts','map card','L32','SB3L','BACK3X','late target bin','all quoted787 counts'],Eye_exposed=['S2, bins, E8, Omega','map/site/passage/gap receipts','b110.904'],no_recovery_or_Eye_authorization=True))
write(D/'ADAPTER_IMPORT.json',dict(ok=True,books=[(b['book'],b['language'],len(b['alphabet']))for b in T.S.books()],SB3L_plan=B782.plan782('IRREG_SB3L'),F1L_plan=B782.plan782('K0_F1L'),FSL_plan=B782.plan782('K0_FSL')))
checkpoint('pins')

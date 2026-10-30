"""One pre-pilot source-instrument repair, preserving initial frozen bytes."""
from common701 import *
import shutil
clock('single_logic_repair_before')
g=G/'pre_repair';g.mkdir(exist_ok=False)
for name in ('geometry701.cjs','run701.py','PRE_PILOT_SEAL.json','CONTROLS.json','PHYSICAL_A.json','PHYSICAL_CHECKPOINT.json','FINALIZER_CONTROLS.json'):
 shutil.copy2(D/name,g/name)
for name in ('physical','writer_rehearsal'):
 shutil.move(str(G/name),str(g/name))
p=D/'geometry701.cjs';s=p.read_text()
s=s.replace("if(!same(u.states[at+24],v.states[at+24])||!same(u.states[at+28],v.states[at+28])||!same(u.states[at+32],v.states[at+32])||!same(u.states[at+36],v.states[at+36]))continue;", "// Count all symbolic mask-compatible fork windows, including a rejoin\n  // completed by the first common closing input. Requiring full equality\n  // before that input was unnecessarily restrictive.\n  const closed=same(u.states[at+32],v.states[at+32])&&same(u.states[at+49],v.states[at+49]);")
s=s.replace("events.push({pair:[i,j],position:at});", "events.push({pair:[i,j],position:at,fully_closed:closed});")
s=s.replace("any:events.length,events", "any:events.length,closed:events.filter(e=>e.fully_closed).length,events")
p.write_text(s)
p=D/'run701.py';s=p.read_text().replace("run=sum(by[a,t]['run13'] for t in ts);exact=", "run=sum(len(by[a,t]['run_events']) for t in ts);exact=")
s=s.replace("-sum(by[a,t]['run13'] for t in ts)", "-sum(len(by[a,t]['run_events']) for t in ts)")
s=s.replace("logic_repairs=0,formatting_repairs=0", "logic_repairs=1,formatting_repairs=0")
p.write_text(s)
save('REPAIR.json',dict(status='ONE_LOGIC_REPAIR_BEFORE_PILOT',reason='The source-only A instrument required complete equal state before the first common input. Such an input can itself finish the aggregate rejoin while emitting an equal symbol; the old criterion could undercount supported forks. A now counts every shared-plaintext geometry with the exact symbolic address mask; complete state closure is an additional reported flag, not a counting precondition.',additional_interpretation='Pilot exception and selection count actual run events; exact intervals/sign tests use whole-group event indicators. This resolves the prompt wording before any pilot draw.',preserved=pin(g/'PRE_PILOT_SEAL.json'),source_key_arms_thresholds_seeds_unchanged=True,rerun='All lock/covariance/codec/mask/finalizer and full-size physical controls; same physical seeds; no fresh statistical groups drawn yet',repairs_remaining=0))
clock('single_logic_repair_checkpoint')

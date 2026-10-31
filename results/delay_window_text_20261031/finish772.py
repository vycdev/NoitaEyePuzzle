print('772_FINISH_DELIVERY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import deliver772 as T,close772 as Q,disposition772 as Z
clock('delivery_before',delivery=True)
assert read(D/'VALIDATION.json')['final_label']=='NO_SOURCE'
Q.audit();T.report();T.fold_ledger();Q.ledger_finish();Q.map_update();Q.qualifications();Z.editorial()
# Finish the Stage1 prose from the frozen saved-data table; no extra criterion.
tr=read(D/'TRIM_AUDIT.json');out={}
for name,g in tr['cells'].items():
 if not name.startswith('R63'):continue
 b={k:v for k,v in g['by_length'].items()if int(k)>=27}
 out[name]=dict(windows=sum(v['n']for v in b.values()),detected=sum(v['detected']for v in b.values()),suffix3_bad=sum(v['suffix3_bad']for v in b.values()),earlier_clock_later=sum(v['earlier_clock_later']for v in b.values()))
assert all(v['suffix3_bad']==0 and v['earlier_clock_later']==0 for v in out.values())
save('LONG_WINDOW_TRIM_SUMMARY.json',dict(classification='DESCRIPTIVE',groups=out,source='TRIM_AUDIT.json',no_new_gate=True))
p=ROOT/'notes/DELAY_WINDOW_TEXT_20261031.md';text=p.read_text();paragraph='For the saved R63 windows of length at least27, only the initial clocks violate a common relabelling; every suffix from clock3 is consistent and no conflict starts later. Detection still misses some of these windows: '+canon(out)+'. Thus the machine’s inconsistency is confined to its settle, but detector survival is not explained by trim alone. [Long-window summary](../results/delay_window_text_20261031/LONG_WINDOW_TRIM_SUMMARY.json).'
text=text.replace('Unbuilt agent-only ideas, ranked by cheapness times plausibility:',paragraph+'\n\nUnbuilt agent-only ideas, ranked by cheapness times plausibility:')
budget=read(D/'STAGE_BUDGET_AUDIT.json');text+='\nActual stage timing, in measured UTC-as-awake seconds: '+canon(budget['seconds'])+'. Stage4 includes the origin/fallback wait, borrows '+str(budget['stage4_borrowed_seconds'])+'seconds from '+str(budget['unused_earlier_seconds'])+'unused earlier-stage seconds, and fits that allowance. The doubled component forecast applied the frozen shrink before the first main case; report-only cells are NOT_RUN, the two smaller cells stop at2048 and the four larger cells at4096. Validation and delivery reserves were retained. [Stage budget](../results/delay_window_text_20261031/STAGE_BUDGET_AUDIT.json).\n'
ep=D/'ENDPOINT_CONVENTION_AUDIT.json'
if ep.exists():
 e=read(ep);text+='\nLATE_DESCRIPTIVE endpoint audit: '+str(e['all_identical'])+' that strict half-open overlap and the frozen touching-interval merge agree, with '+str(len(e['differences']))+' differing blocks. This does not change any primary counter or label. [Endpoint convention](../results/delay_window_text_20261031/ENDPOINT_CONVENTION_AUDIT.json).\n'
else:
 text+='\nLATE_DESCRIPTIVE: the extra endpoint-convention census did not finish its200second cap. Frozen merged-window statistics join touching intervals as well as overlaps; no primary label uses them. This extra table has zero weight and changes no source, row or verdict.\n'
p.write_text(text)
sys.argv=['deliver772.py','helpers','build_research_map.py'];T.helpers()
checkpoint('delivery_documents')

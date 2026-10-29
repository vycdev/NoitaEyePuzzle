import json,datetime
from pathlib import Path
import validate241 as V
O=Path(__file__).resolve().parent
lib=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl');a=[json.loads(l) for l in lib.open()];a=[q for q in a if q['id']=='TB3' and not q.get('control')];r=V.rng(266000000,'plan-selection');parts=[]
for lang in ['en','fi']:
 seq=sorted((q for q in a if q['language']==lang),key=lambda q:q['trial']);parts.append(r.shuffle(seq)[:20])
sel=json.loads((O/'SELECTION.json').read_text());expected=[(parts[g%2][g//2]['trial'], 'en' if g%2==0 else 'fi') for g in range(40)];assert [(q['source_trial'],q['language']) for q in sel]==expected;assert len({q['source_trial'] for q in sel})==40
for q in json.loads((O/'TOPOLOGY.json').read_text()):assert q['plans']==[V.copy_plan(266000000,q['group'],'fixed-topology',c) for c in range(6)]
(O/'SELECTION_AUDIT.json').write_text(json.dumps({'status':'PASS','independently_reconstructed_plans':40,'distinct_plans':40,'independent_topology_plans':240,'pilot_language_counts':{'en':4,'fi':4},'main_language_counts':{'en':16,'fi':16},'development_history':'First independent selection audit used an absent optional control property and raised KeyError; fixed with default false and rerun before freeze. First freeze attempts failed because audit receipt was absent; no pilot draws.','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')

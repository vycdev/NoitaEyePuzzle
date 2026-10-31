print('777_BACKFILL_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common777 import *
folder=G/'menu';old={(r['trial'],r['id']):r for r in rows(folder/'rows.jsonl')};new=[];receipt=[];native()
for q in rows(folder/'packets.jsonl'):
 r=old[q['trial'],q['id']];v=measure(q)
 for k in r:assert r[k]==v[k]if k in v else k in ['law_seal','settling','fair_plan_hash','action_orbit','map_detected'],k
 r.update({k:v[k]for k in ['mode','plan_hash','gap_counts','Omega']});new.append(r);receipt.append(dict(trial=r['trial'],id=r['id'],mode_from_packet=True,Omega=r['Omega']))
p=folder/'rows_before_metadata.jsonl';assert not p.exists();(folder/'rows.jsonl').rename(p)
with(folder/'rows.jsonl').open('x')as f:
 for r in new:f.write(canon(r)+'\n')
save('MENU_METADATA_PROOF.json',dict(primary_values_identical=True,rows=len(new),additions=receipt,old_rows_sha256=sha(p),new_rows_sha256=sha(folder/'rows.jsonl'),reason='W.measured omits mode/plan_hash; copied existing packet metadata, added exact short-gap Omega; no law, numeric primary counter, choice or packet changes'))
r=read(D/'REPAIRS.json');r['events'].append(dict(kind='pre_stage5_no_value',description='Row validator found missing mode metadata before control fixtures completed. Backfilled mode/plan_hash from sealed packets and exact short-gap/Omega counts by replay; all preexisting primary values proved identical. No redraw needed.'));save('REPAIRS.json',r)

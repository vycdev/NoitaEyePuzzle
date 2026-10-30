import json,subprocess,time,datetime
from pathlib import Path
from instrument700 import lag,decide
P=Path('results/dp24_prototype_leverage_20261030');G=P/'generated';B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030/generated');t=time.monotonic()
pilot=json.loads((P/'PILOT.json').read_text())['trials']; selected=pilot[::2]; assert len(selected)==8
jobs=[x for x in json.loads((B/'main.jobs.json').read_text()) if x['trial'] in selected];(G/'regeneration.jobs.json').write_text(json.dumps(jobs,separators=(',',':')))
dest=G/'regeneration.jsonl';assert not dest.exists()
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'factory/worker662.cjs'),str(G/'regeneration.jobs.json'),str(dest),'main','9999999999'],check=True)
expected={(q['trial'],q['id']):q for q in map(json.loads,(B/'main.jsonl').open()) if q['trial'] in selected};actual=[json.loads(x) for x in dest.open()]; assert len(actual)==len(expected)==32
rows={(r['trial'],r['id']):r for r in json.loads((B/'main_rows.json').read_text())}
for q in actual:
 assert q==expected[q['trial'],q['id']]
 l=lag(q['S']);d=decide(rows[q['trial'],q['id']],l);assert all(d[k]==rows[q['trial'],q['id']][k] for k in d)
out={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-t,'trials':selected,'packets':32,'full_packet_equality':True,'own_lag_and_decisions':True,'factory':'copied factory sources; ROOT adapted to cwd; supplied deadline only, no producer reducers'};(P/'REGENERATION.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

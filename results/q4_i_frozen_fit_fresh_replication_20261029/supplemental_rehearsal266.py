"""Post-seal supplemental negative checks; no scientific changes."""
import copy,json,subprocess
from pathlib import Path
import final266 as Z, validate241 as V
O=Path(__file__).resolve().parent;G=O/'generated';packets=[json.loads(x) for x in (G/'main_packets.jsonl').open()];base=Z.export(packets);routes=[]
for name in ('ciphertext','key'):
 altered=copy.deepcopy(packets)
 if name=='ciphertext':altered[0]['S'][0][0]=(altered[0]['S'][0][0]+1)%83
 else:altered[0]['key']['deck'][0]=altered[0]['key']['deck'][1]
 doc=Z.export(altered) # recomputes row provenance and footer
 assert doc['footer']==Z.sha(Z.canonical(doc['rows']))
 try:V.physical(altered[0]);raise RuntimeError('corruption accepted')
 except (AssertionError,KeyError):routes.append(name+'_physical_rejected')
 try:Z.finalizer(doc,packets);raise RuntimeError('corruption accepted')
 except AssertionError:routes.append(name+'_provenance_rejected')
r=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker266.cjs'),'invalid-mode'],stdout=subprocess.PIPE,stderr=subprocess.PIPE);assert r.returncode!=0 and b'mode' in r.stderr;routes.append('real_worker_failure_nonzero')
(O/'SUPPLEMENTAL_REHEARSAL.json').write_text(json.dumps({'status':'PASS','routes':routes,'timing':'post-seal; before-pilot rehearsal used abstract payload corruption and simulated worker failure, not actual packet/key corruption or a real worker failure','no_pipeline_change':True},indent=2)+'\n')

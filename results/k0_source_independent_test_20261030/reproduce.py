"""Regenerate science in a new owned directory; never overwrite original receipts."""
import json
import shutil
import subprocess
import sys
from common import *

tag=sys.argv[1]
assert tag and all(c.isalnum() or c=='_' for c in tag)
dest=G/('replay_'+tag);dest.mkdir()
for q in json.loads((O/'PILOT_SEAL.json').read_text())['files']:assert pin(ROOT/q['path'])==q
for name in ['common.py','scorer.py','pilot.py','worker.cjs','source_271.cjs','stage1.py','toys.cpp']:
    text=(O/name).read_text()
    if name=='common.py':text=text.replace('ROOT=O.parents[1]','ROOT=Path('+repr(str(ROOT))+')')
    if name=='worker.cjs':text=text.replace("ROOT=path.resolve(O,'../..')",'ROOT='+json.dumps(str(ROOT)))
    if name=='source_271.cjs':text=text.replace("ROOT=path.resolve(__dirname,'../..')",'ROOT='+json.dumps(str(ROOT)))
    (dest/name).write_text(text)
(dest/'generated/tmp').mkdir(parents=True)
(dest/'generated/cache').mkdir()
shutil.copyfile(O/'START.json',dest/'START.json')
driver="""
import json,sys,hashlib
from common import *
from pilot import plans,run_worker,parse_packets,finish
from stage1 import main as toys
original=Path(sys.argv[1]);toys()
def strip_time(z):
    if isinstance(z,dict):return {k:strip_time(v) for k,v in z.items() if k not in ('seconds','seconds_including_replay')}
    if isinstance(z,list):return [strip_time(x) for x in z]
    return z
for name in ('EXACT_SUPPORT.json','STRUCTURAL_COUNTEREXAMPLES.json','COUNTING_BOUND.json'):
    assert strip_time(json.loads((O/name).read_text()))==strip_time(json.loads((original/name).read_text()))
ca_path=run_worker('calibration',plans('calibration',379100000,32));ca,_=parse_packets(ca_path,'calibration')
ev_path=run_worker('evaluation',plans('evaluation',379200000,8));ev,_=parse_packets(ev_path,'evaluation')
assert finish(ca,ev)==json.loads((original/'PILOT.json').read_text())
for phase in ('calibration','evaluation'):
    for suffix in ('packets.jsonl','scores.json'):
        name=phase+'_'+suffix
        assert hashlib.sha256((G/name).read_bytes()).digest()==hashlib.sha256((original/'generated'/name).read_bytes()).digest()
save('REGENERATION.json',dict(status='PASS',exact_support_and_counterexamples_identical=True,all448_packets_byte_identical=True,all_scores_and_final_verdict_identical=True,path_only_copy_adaptations=True))
"""
(dest/'driver.py').write_text(driver)
subprocess.run([sys.executable,str(dest/'driver.py'),str(O)],check=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','TMPDIR':str(dest/'generated/tmp')},timeout=1800)
save('REGENERATION_'+tag.upper()+'.json',json.loads((dest/'REGENERATION.json').read_text())|dict(replay_directory=str(dest.relative_to(ROOT))))

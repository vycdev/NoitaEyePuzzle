"""Owned adapter of COLLECT1088_READY, terminal frozen-job provenance only.

The old job input is authenticated inside the collector; no new design consumes
it. The single new-design Eye import remains in Stage5 after FREEZE1169.
"""
from m100_1169_common import *
import copy,shutil

def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=sha(p))
IDS=['M69-03','M69-10','M69-04']
defs(ROOT/'scripts/jp1088_collect.py',{'require_terminal','safe_file','intervals','collect'},globals())
if __name__=='__main__':
    state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip();assert state in ('finished','expired')
    base=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-m69_queue_1082/results/m69_queue_1082/generated');dest=R/'longjob_m69';dest.mkdir(parents=True,exist_ok=True)
    result=collect(base,read(ROOT/'results/joint_passage_1088_20261106/COLLECT_PLAN1088.json'),'long job: m69_queue_1082 '+state,G/'longjob_collection/COLLECTED.json')
    copied=[]
    for n in ('RESULT.json','PROGRESS.json'):
        shutil.copyfile(base/n,dest/n);copied.append(pin(dest/n))
    compact={k:v for k,v in result.items() if k!='chunks'};compact['full_chunk_manifest']=pin(G/'longjob_collection/COLLECTED.json');compact['copied']=copied
    write(dest/'COLLECTED1169.json',compact)
    print(canon({k:result[k] for k in ('verdict','remaining_eye_seeds','chunk_count','keys')}),flush=True)

"""Read-only replay of unchanged942 Eye coverage/seals; never searches a key."""
import json,hashlib
from pathlib import Path
from jlp948_a30load import bootstrap
bootstrap()
from a30_speed942_eye import audit
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_labelprop_20261102'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def collect(clone):
 g=Path(clone)/'results/joint_labelprop_20261102/generated/L1_RUNTIME';base=g/'eye_L1';result=read(g/'RESULT.json');assert result['complete']
 ns=audit(base/'null_search');ps=audit(base/'parent_search');assert len(ns)==4 and all(x['accepted_count']==0 for x in ns);assert len(ps)==1
 assert result['accepted_keys']==ps[0]['accepted_count']and result['null_counts']==[x['accepted_count']for x in ns]
 manifest=read(base/'parent_search/MANIFEST.json');assert manifest['null_seal_sha256']==sha(base/'null_search/ALL_OUTPUTS_SEALED.json')
 assert result['source_sha256']==read(R/'STAGE_G/L1_EYE_FREEZE.json')['input_sha256']
 out=dict(label='PASS',null_accepted_keys=[x['accepted_count']for x in ns],parent_accepted_keys=ps[0]['accepted_count'],null_tested_words=[x['tested_words']for x in ns],parent_tested_words=ps[0]['tested_words'],all5_exhaustive_chunk_coverages_and_hashes_replayed=True,null_seal_releases_parent=True,original942_audit_source_sha256=sha(ROOT/'scripts/a30_speed942_eye.py'),numerical_searches=0)
 (R/'STAGE_G/L1_EYE_COVERAGE_REPLAY.json').write_text(json.dumps(out,indent=2)+'\n');return out

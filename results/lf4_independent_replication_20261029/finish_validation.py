"""Complete clean replay from serialized records after the type-only assertion."""
import json,hashlib
from pathlib import Path
import postseal_validate as adapter
from postseal_validate import pipeline
from study import clock,enrich,sha,geometry
O=Path(__file__).resolve().parent;G=O/'generated'
def main():
 clock('resume_serialized_replay',reserve=1200)
 protocol=json.loads((O/'STUDY_SEAL.json').read_text());ids=protocol['main_ids'];expected=[(t,a,c) for t in ids for a in ('LF4','K0','TB3') for c in (False,True)]
 orig={g['trial']:g for g in map(json.loads,(G/'main.jsonl').read_text().splitlines())};replay=list(map(json.loads,(G/'replay.jsonl').read_text().splitlines()))
 assert [g['trial'] for g in replay]==protocol['replay_ids'] and all(orig[g['trial']]==g for g in replay);geometry(replay);clock('eight_serialized_replay_pass',reserve=1200)
 closed=G/'main_closed.jsonl';seal=json.loads((O/'CLOSED_SEAL.json').read_text());assert sha(closed)['sha256']==seal['closed']['sha256']
 rows=pipeline.validate(closed,expected); rebuilt=enrich({'cells':pipeline.summarize(rows),'signs':pipeline.signs(rows)},rows)
 normalized=json.loads(json.dumps(rebuilt,allow_nan=False)); original=json.loads((O/'MAIN.json').read_text());assert normalized==original
 clean=G/'clean';clean.mkdir(exist_ok=False); data=json.dumps(normalized,sort_keys=True,separators=(',',':'),allow_nan=False).encode();(clean/'main.json').write_bytes(data)
 out={'records':len(rows),'original_packets':192,'null_packets':192,'original_characters':192*1027,'physical_roundtrips':'both independent encoders and decoders per original during generation','null_invariants':'fixed prefix/fork, common block permutation, exact body histograms, no doubles','replay_ids':protocol['replay_ids'],'replay_exact_json':True,'clean_tables_equal':True,'clean_sha256':sha(clean/'main.json')['sha256'],'closed_sha256':sha(closed)['sha256'],'postseal_validator_adapter':'restores integer run histogram keys on JSON loading; frozen original files and estimands unchanged','replay_comparison_fix':'compare reloaded JSON on both sides instead of memory integer keys against JSON string keys'}
 (O/'VALIDATION.json').write_text(json.dumps(out,indent=2)+'\n');clock('validation_complete');print(json.dumps({'decision':original['decision'],'signs':original['signs']},indent=2))
if __name__=='__main__':main()

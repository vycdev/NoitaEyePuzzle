"""Check guarded shared-source replay against the two named saved base records."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent;gen=root/'generated';got={x['trial']:x for x in map(json.loads,(gen/'provider_replay.jsonl').open())}
src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/generated/main_base.jsonl')
saved={x['trial']:x for x in map(json.loads,src.open()) if x['trial'] in got}
assert set(got)=={236100006,236100000} and got==saved
(gen/'provider_replay_check.json').write_text(json.dumps({'status':'PASS','groups':sorted(got),'comparison':'complete base and book_text exact','timing':'post-census-seal; shared 121 provider, not independent source constructor'})+'\n')
print('PASS complete shared source replay, both languages')

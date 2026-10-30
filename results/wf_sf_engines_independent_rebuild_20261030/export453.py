"""Minimal selector: export source and scalar key draws, never producer arrays or scores."""
import hashlib,json,pathlib
D=pathlib.Path('results/wf_sf_engines_independent_rebuild_20261030/generated')
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon26_return_timing_20261030/generated/pilot_packets.jsonl')
b=P.read_bytes()
assert len(b)==10374157 and hashlib.sha256(b).hexdigest()=='3cb613f85091e21fde26bbacd30998f96ad411669b359c4217ac4f8c85b57c00'
rows=[]
for line in b.splitlines():
 q=json.loads(line)
 if q['id'] in ('WF00','WF11','SF11') and not q['control']:
  k=q['key']; rows.append(dict(id=q['id'],trial=q['trial'],language=q['language'],pt=q['pt'],alpha=k['params']['alpha'],beta=k['params']['beta'],choices=k['choices'],book=q['book'],edits=q['edits'],source_attempts=q['source_attempts']))
assert len(rows)==24 and len({(x['id'],x['trial']) for x in rows})==24
(D/'selectors.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')

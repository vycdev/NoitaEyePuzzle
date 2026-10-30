#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';pilot=json.loads((G/'pilot_profile.json').read_text());selected={c:set(pilot[c]['blocks']) for c in ('644','662')};roles={'644':{'R_6_3','R_6_3_NULL','K0'},'662':{'DP24','DP24_NULL','K0'}}
paths={'644':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/packets.jsonl'),'662':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030/generated/main.jsonl')};out=[]
for c,path in paths.items():
 for line in path.open():
  q=json.loads(line)
  if q['trial'] in selected[c] and q['id'] in roles[c]:out.append({'cohort':c,'trial':q['trial'],'id':q['id'],'S':q['S'],'H':q['H']})
assert len(out)==96
(G/'audit_input.json').write_text(json.dumps(out,separators=(',',':')))

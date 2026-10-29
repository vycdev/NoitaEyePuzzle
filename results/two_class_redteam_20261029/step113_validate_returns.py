import json,sys,importlib.util,collections
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));import step113_independent as I
spec=importlib.util.spec_from_file_location('saved_onset','/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/onset.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
with (P/'generated/confirm_packets.jsonl').open() as f:packets=[q for q in map(json.loads,f) if q['level']==3]
err=0
for q in packets[:32]:
 x=I.measure(q,[24,24,24,5,9,5,20,20,20]);y=m.recount(q['S']);assert x['S2']==y['S2']==q['values']['S2'];err=max(err,abs(x['E8']-y['E8']))
assert err<=1e-9
out={'packets':32,'S2_agreement':32,'E8_max_difference':err,'book_allocation':dict(collections.Counter(str(q['book']['id']) for q in packets)),'note':'Post-confirmation supplementary independent scalar cross-check; pre-pilot saved-score timing limitation remains.'}
(P/'RETURN_VALIDATION.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

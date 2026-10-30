import pathlib,json
D=pathlib.Path(__file__).resolve().parent;P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/packets.jsonl');pending={};n=0
for line in open(P):
 p=json.loads(line)
 if p['id'] not in ('R_6_3','K0'):continue
 t=p['trial'];x=(p['source_hash'],p['pt'],p['key']['deck'],p['language'],p['book']['id'])
 if t not in pending:pending[t]=x
 else:
  assert pending.pop(t)==x,(t,p['id']);n+=1
assert not pending and n==4096
(D/'PAIRING.json').write_text(json.dumps({'status':'PASS','blocks':n,'compared':'complete source plaintext, source hash, initial deck, language and book'},indent=2)+'\n');print('pairing PASS',n)

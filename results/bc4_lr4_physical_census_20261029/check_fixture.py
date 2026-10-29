import json,hashlib,pathlib
from candidate import make_key,Scatter
p=pathlib.Path(__file__).parent
rows=json.loads((p/'generated/oracle_saved.json').read_text()); states=0;chars=0
for row in rows:
 k=make_key(row['arm'],row['base'],row['trial'],row['control'],238000000)
 assert k==row['key'],(row['arm'],row['language'],'key')
 m=Scatter(k,238000000)
 for pt,expected in zip(row['pt'],row['trace']):
  ct,trace=m.codec(pt,trace=True)
  assert ct==expected['out'] and trace==expected['states'],(row['arm'],row['language'],'trace')
  assert m.codec(ct,decode=True)[0]==pt
  states+=len(trace);chars+=len(pt)
receipt=dict(status='PASS',namespace=238000000,scope='Saved fixture development oracle; no fresh draws',packets=len(rows),states=states,characters=chars,arms=['TB3','BC4','LR4'],languages=['en','fi'])
(p/'FIXTURE_CHECK.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))

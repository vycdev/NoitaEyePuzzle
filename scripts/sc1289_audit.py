"""Independent literal-deck replay, child accounting and owned artifact seals."""
from sc1289_common import *

def physical(texts,T,q):
 n=len(q);a=len(T);rs=list(range(0,81,3)) if (n,a)==(83,27) else [n*j//a for j in range(a)]
 inverse=[0]*n
 for glyph,card in enumerate(q):inverse[card]=glyph
 result=[]
 for text in texts:
  deck=inverse[:];row=[]
  for letter in text:
   row.append(deck[rs[letter]]);deck=deck[1:]+deck[:1];seen=set()
   for root in range(n):
    if root in seen:continue
    cycle=[];v=root
    while v not in seen:seen.add(v);cycle.append(v);v=T[letter][v]
    assert v==root
    if len(cycle)>1:
     start=deck[cycle[0]]
     for u,v in zip(cycle,cycle[1:]):deck[u]=deck[v]
     deck[cycle[-1]]=start
  result.append(row)
 return result

def main():
 clock('audit_begin');h=modules();certs=0;prefixes=0;chars=0;rows=[]
 # Exact owned outputs only; no historical retained-answer path is read.
 for op in sorted((G/'outputs').glob('*.json')):
  if any(x in op.name for x in ('.layers.','.progress.','.soft.','.round.','.equivalence.','.name_constants.')):continue
  try:o=read(op)
  except ValueError:continue
  if 'keys' not in o:continue
  ip=G/'inputs'/op.name
  if not ip.exists():
   if op.name.startswith('roundtrips.json.'):
    index=int(op.name.rsplit('.',1)[1]);p,_=h.plant('FI' if index==2 else 'EN',1285000000100+index,26,30,'T','pilot')
   else:continue
  else:p=read(ip)
  for key in o.get('keys',[]):
   h.model.verify(p,key);assert physical(key['plaintext'],key['T'],key['q'])==p['ciphertext'];assert all(key['q'][int(g)]==v for g,v in p.get('fixed_names',{}).items());certs+=1
  lp=Path(str(op)+'.layers.json')
  if lp.exists():
   for layer in read(lp)['layers']:
    if not layer.get('complete'):continue
    key=layer['model'];depth=layer['depth'];pt=[r[:depth] for r in p['crib']]
    assert h.model.legal(key['T'],p.get('n',83),p.get('a',27),2)
    assert physical(pt,key['T'],key['q'])==[r[:depth] for r in p['ciphertext']]
    assert all(key['q'][int(g)]==v for g,v in p.get('fixed_names',{}).items());prefixes+=1;chars+=sum(map(len,pt))
  rows.append(dict(output=pin(op),status=o['status'],certificates=len(o.get('keys',[]))))
 # The known-key child names end with .0/.1/.2 rather than .json.
 for i in range(3):
  op=G/'outputs'/('roundtrips.json.'+str(i));o=read(op);p,_=h.plant('FI' if i==2 else 'EN',1285000000100+i,26,30,'T','pilot');key=o['keys'][0];h.model.verify(p,key);assert physical(key['plaintext'],key['T'],key['q'])==p['ciphertext'];certs+=1
 events=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
 launched={(z['tag'],z['pid']) for z in events if z['event']=='launch'};reaped={(z['tag'],z['pid']) for z in events if z['event']=='reap'};assert launched==reaped
 live=set();maxlive=0
 for z in events:
  pair=(z['tag'],z['pid'])
  if z['event']=='launch':live.add(pair);maxlive=max(maxlive,len(live))
  else:live.remove(pair)
 assert maxlive<=2
 for row in read(R/'PINS.json')['files']+read(R/'HARNESS_PINS.json')['files']:assert pin(ROOT/row['snapshot']['path'])==row['snapshot']
 dump('OUTPUT_SEAL',dict(rows=rows))
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/cache/' not in str(p) and '/tmp/' not in str(p)]
 dump('BULK_MANIFEST',dict(files=files,bytes=sum(x['bytes'] for x in files),dependencies='Python3.12,numpy,scipy,python-sat Glucose4',regenerate='New owner-directed unscored replay: SC1289_REFIT=unique_tag /Users/vycdev/eyeloop/venv/bin/python -B scripts/sc1289_refit.py. Timed native search may vary; historical receipts are not overwritten. Practice EN/FI seeds1266000030000/1; k8 FI seed1266000010081; known-key seeds1285000000100..102.',retained_answers_read=False))
 dump('REPLAY',dict(status='PASS',full_certificates=certs,prefix_checks=prefixes,prefix_characters=chars,children_launched=len(launched),children_reaped=len(reaped),maximum_simultaneous_workers=maxlive,pins_preserved=True,independent_literal_cycle_replay=True,owner_gate_credit=0))
 checkpoint('AUDIT');print('AUDIT PASS',certs,prefixes,flush=True)
if __name__=='__main__':main()

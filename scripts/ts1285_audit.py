"""Post-seal grading with regenerated synthetic answers and literal replay."""
from ts1285_common import *
from ts1285_tables import main as seal_tables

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
 seal_tables();h=modules();grades=[];certs=0;prefixes=0;chars=0
 for row in read(R/'OUTPUT_SEAL.json')['rows']:
  tag=row['tag'];c=next(json.loads(s) for s in (R/'CALLS.jsonl').read_text().splitlines() if json.loads(s)['tag']==tag)
  p=read(ROOT/c['input']['path']);o=read(ROOT/c['output']['path']);op=ROOT/c['output']['path']
  for key in o.get('keys',[]):
   h.model.verify(p,key);assert physical(key['plaintext'],key['T'],key['q'])==p['ciphertext']
   assert all(key['q'][int(g)]==v for g,v in p.get('fixed_names',{}).items());certs+=1
  lp=Path(str(op)+'.layers.json')
  if lp.exists():
   for layer in read(lp)['layers']:
    if not layer['complete']:continue
    k=layer['model'];d=layer['depth'];pt=[rr[:d] for rr in p['crib']]
    assert physical(pt,k['T'],k['q'])==[rr[:d] for rr in p['ciphertext']];assert all(k['q'][int(g)]==v for g,v in p.get('fixed_names',{}).items());prefixes+=1;chars+=sum(map(len,pt))
  grades.append(dict(tag=tag,status=o['status'],certified=bool(o.get('keys')),seconds=c['seconds'],layers=o.get('layers'),reason=o.get('reason')))
  if tag=='roundtrips':
   for i in range(3):
    pp,a=h.plant('FI' if i==2 else 'EN',1285000000100+i,26,30,'T','pilot');key=read(str(op)+'.'+str(i))['keys'][0]
    assert physical(key['plaintext'],key['T'],key['q'])==pp['ciphertext'];certs+=1
 dump('GRADE',dict(utc=utc(),rows=grades,full_certificates=certs,prefix_checks=prefixes,prefix_characters=chars,retained_answers_read=False,owner_gate_credit=0))
 events=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
 launched={(v['tag'],v['pid']) for v in events if v['event']=='launch'};reaped={(v['tag'],v['pid']) for v in events if v['event']=='reap'};assert launched==reaped
 for row in read(R/'PINS.json')['files']+read(R/'HARNESS_PINS.json')['files']:assert pin(ROOT/row['snapshot']['path'])==row['snapshot']
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/cache/' not in str(p) and '/tmp/' not in str(p)]
 dump('BULK_MANIFEST',dict(utc=utc(),files=files,bytes=sum(r['bytes'] for r in files),dependencies='Python3.12,numpy,scipy,python-sat Glucose4',regenerate='New owner-directed unscored rerun: TS1285_REFIT=unique_tag /Users/vycdev/eyeloop/venv/bin/python -B scripts/ts1285_refit.py. New run receipts and bulk stay under generated/ts1285/refits/TAG. Public body fallbacks use the pinned corpus URLs and require matching hashes. Baseline pilots regenerate from seeds1266000030000/1; k8 FI seed1266000010081; three known-key seeds1285000000100..102. Timed results vary and never regrade originals.',historical_pins_preserved=True))
 dump('REPLAY',dict(status='PASS',full_certificates=certs,prefix_checks=prefixes,prefix_characters=chars,children_launched=len(launched),children_reaped=len(reaped),pins=True,seals=True,literal_physical_cycle_replay=True))
 checkpoint('AUDIT');print('AUDIT PASS',certs,prefixes,flush=True)
if __name__=='__main__':main()

"""Independent card-to-slot/context interpreter for task-owned public plants."""
import sys,json,hashlib,itertools,datetime as dt
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/fingerprint_catalogue_20261029';GEN=OUT/'generated'
def read(p):return json.loads(p.read_text())
def inverse(p):
 q=[None]*len(p)
 for i,x in enumerate(p):q[x]=i
 assert None not in q
 return q
def power_image(p,x,n):
 for _ in range(n):x=p[x]
 return x
def independent(k,pt):
 if k.get('context'):
  result=[];previous=None;word=0;history=[];word_hash=0;counter=0
  for a in pt:
   phase=counter-word
   if k['kind']=='U1':chart=k['charts'][sum(history)%3]
   elif k['kind']=='U2':
    p,q=k['param'];chart=[power_image(k['charts'][2],power_image(k['charts'][1],x,word%p),(word//p)%q) for x in range(83)]
   else:chart=k['charts'][(counter//k['param'])%3]
   values=[k['labels'][chart[(j+phase)%83]] for j in range(83)]
   choices=[v for v in values if v!=previous]
   assert len(choices)==(83 if previous is None else 82) and len(set(choices))==len(choices)
   result.append(choices[a]);previous=choices[a];counter+=1
   if a==k['A']-1:
    if k['kind']=='U1':history=(history+[word_hash%3])[-k['param']:]
    word_hash=0;word+=1
   else:word_hash=(word_hash+a+1)%3
  return result
 positions=inverse(k['deck']);result=[]
 for a in pt:
  value=positions.index(k['read'][a]);result.append(value)
  if k['family']=='anchor':
   positions=[k['Q'][x] for x in positions]
   x=k['Q'][k['read'][a]];y=k['target'][a if k['variant']=='site' else value]
   positions=[y if v==x else x if v==y else v for v in positions]
  else:
   action=k['actions'][a] if 'actions' in k else k['shuffles'][k['classes'][a]]
   inv=inverse(action);positions=[inv[x] for x in positions]
 return result
def run():
 protocol=read(OUT/'PROTOCOL.json');freeze=read(OUT/'FREEZE.json')
 assert hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest()==freeze['protocol']['sha256']
 for p in freeze['code']:assert hashlib.sha256((ROOT/p['path']).read_bytes()).hexdigest()==p['sha256']
 contexts='--contexts' in sys.argv
 files=sorted(GEN.glob('ENCODER_*_AUDIT.json' if contexts else 'pilot_*_AUDIT.json'));characters=0;passages=0;kinds={};all83=0
 for file in files:
  z=read(file);S=z['S'];pt=z['p']['pt'];k=z['k'];kind=k.get('kind',k.get('family'));kinds[kind]=kinds.get(kind,0)+1
  for a,b in zip(pt,S):assert independent(k,a)==b;characters+=len(a)
  assert all(a!=b for s in S for a,b in zip(s,s[1:]));all83+=len(set(sum(S,[])))==83
  lcp=[]
  for i,s in enumerate(S):
   for u in S[i+1:]:lcp.append(next((t for t,(a,b) in enumerate(zip(s,u)) if a!=b),min(len(s),len(u))))
  assert lcp==[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
  for h in z['H']:
   x=S[h['i']][h['start']:h['end']];y=S[h['j']][h['other_start']:h['other_end']]
   pairs=set(zip(x,y));assert len(pairs)==len(set(x))==len(set(y))
   assert set(map(tuple,h['arrows']))==pairs
   assert len(x)>=24 and len(x)-len(set(x))>=3 and 4*sum(a==b for a,b in zip(x,y))<=len(x)
   passages+=1
 result=dict(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),audit_packets=len(files),independently_reencrypted_characters=characters,selected_passage_maps_checked=passages,by_encoder=kinds,packets_using_all83_labels=all83,all_keys_and_opening_trees_valid=True,all_no_doubles=True,all_frozen_code_pins_match=True,scope='Only task-generated public synthetic audit packets. Card-to-slot interpreter independent of production slot-to-card encoder; context interpreter independently applies powers and explicit excluded-label pools. No Eye data or recovery claim.')
 filename='INDEPENDENT_ENCODER_AUDIT.json' if contexts else 'INDEPENDENT_AUDIT_FINAL.json' if '--final' in sys.argv else 'INDEPENDENT_AUDIT.json'
 with (OUT/filename).open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps(result))
if __name__=='__main__':run()

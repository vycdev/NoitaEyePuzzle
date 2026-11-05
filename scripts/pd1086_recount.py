"""Independent scalar physical deck replay; no production solver import."""
from pd1086_common import *

def parse_packet(p):
 vals=iter(map(int,Path(p).read_text().split()));n,A,K,unknown=[next(vals)for _ in range(4)];bank=[next(vals)for _ in range(A)];h=[next(vals)for _ in range(A)];U=[[next(vals)for _ in range(n)]for _ in range(K)];B=next(vals);ct=[]
 for _ in range(B):l=next(vals);ct.append([next(vals)for _ in range(l)])
 supplied=next(vals);pos=[next(vals)for _ in range(n)]if supplied else None
 return n,A,K,unknown,bank,h,U,ct,pos

def literal(bank,U,pt,naming,h):
 out=[]
 for text in pt:
  deck=naming.copy();body=[]
  for a in text:
   body.append(deck[bank[a]]);old=deck.copy()
   for site in range(len(deck)):deck[site]=old[U[h[a]][site]]
  out.append(body)
 return out

def main():
 clock('stage5_recount_before');journal=[json.loads(s)for s in(G/'calls.jsonl').read_text().splitlines()];latest={c['label']:c for c in journal};rows=[];witnesses=characters=0;superseded=[]
 for c in journal:
  if latest[c['label']]is not c:superseded.append(dict(label=c['label'],reason='Unsealed engineering control rerun; original journal retained, current active qualification uses final exact class-set comparison.'))
 for label,c in latest.items():
  ip=ROOT/c['input']['path'];op=ROOT/c['output']['path']
  if label=='supplied_H27'and c.get('classes')==0:
   ip=G/'inputs/call_supplied_H27_names_only.txt';op=G/'outputs/call_supplied_H27_names_only.json'
  assert sha(ip)==c['input']['sha256'],('input',label)
  assert sha(op)==c['output']['sha256'],('output',label)
  n,A,K,unknown,bank,h,U,ct,pos=parse_packet(ip);o=read(op);seen=set()
  for w in o['witnesses']:
   sig=w['naming'];assert sorted(sig)==list(range(n));hh=w['classmap'];assert len(hh)==A and all(0<=x<K for x in hh);assert unknown or hh==h
   assert len(w['text'])==len(ct)and all(len(x)==len(y)for x,y in zip(w['text'],ct));assert all(0<=a<A for r in w['text']for a in r)
   assert literal(bank,U,w['text'],sig,hh)==ct,(label,'reencryption');flat=tuple(sum(w['text'],[]));assert flat not in seen;seen.add(flat);witnesses+=1;characters+=len(flat)
   if pos is not None:assert all(sig[pos[y]]==y for y in set(sum(ct,[])))
  rows.append(dict(label=label,status=o['status'],classes=len(o['witnesses']),nodes=o['nodes'],output=pin(op),literal_reencryption=True))
 for p in sorted((G/'controls').glob('*.json')):
  x=read(p)
  if 'expected'not in x:continue
  label=p.stem
  # Baseline oracle filenames differ by no prefix; reach names match labels.
  op=G/f'outputs/call_{label}.json';o=read(op);assert {tuple(map(tuple,w['text']))for w in o['witnesses']}=={tuple(map(tuple,w))for w in x['expected']}

 conditional_witnesses=conditional_characters=0
 if(R/'ACTION_ORACLE1086.json').exists():
  props=read(R/'PROPOSALS1086.json')
  conditional_rows=read(R/'ACTION_ORACLE1086.json')['rows']+(read(R/'ACTION_CONTROLS1086.json')['rows']if(R/'ACTION_CONTROLS1086.json').exists()else[])
  for r in conditional_rows:
   if'input_artifact'in r:
    saved=read(ROOT/r['input_artifact']['path']);m=saved['recipe'];ct=saved['ciphertext'];out=read(ROOT/r['output']['path'])
   else:
    m=__import__('pd1086_models').recipe(r['recipe']);idx=int(r['label'][-1]);dev=next(v for v in props['rows']if v['recipe']==r['recipe'])['cases'][idx];ct=read(ROOT/dev['artifact']['path'])['ciphertext'];out=read(ROOT/r['output']['path'])
   for w in out['witnesses']:
    assert sorted(w['naming'])==list(range(m['n']));assert literal(m['bank'],m['actions'],w['text'],w['naming'],w['classmap'])==ct;conditional_witnesses+=1;conditional_characters+=sum(map(len,w['text']))
 write(R/'RECOUNT1086.json',dict(status='PASS',conditional_witnesses=conditional_witnesses,conditional_reencrypted_characters=conditional_characters,active_calls=len(rows),journal_calls=len(journal),statuses=dict(collections.Counter(r['status']for r in rows)),witnesses=witnesses,reencrypted_characters=characters,rows=rows,superseded_unsealed_controls=superseded,scope='Independent literal deck arrays and source ranks, every emitted witness, all active call hashes and reduced complete class sets. Empty/capped calls are not rerun. Superseded first qualification controls are disclosed; no sealed scientific output is overwritten.'))
 clock('stage5_recount_complete',calls=len(rows),witnesses=witnesses,characters=characters)
if __name__=='__main__':main()

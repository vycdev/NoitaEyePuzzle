"""Independent replay of every committed tree and A key, and every input seal."""
from sp1198_controls import *
def main():
 clock('audit_start');counts=collections.Counter();cells=0;seals=0
 for p in sorted((G/'seals').glob('*.json')):
  z=read(p);assert pin(z['input']['path'])==z['input'];x=read(ROOT/z['input']['path']);seals+=1
  if not z['output']:continue
  assert pin(z['output']['path'])==z['output'];o=read(ROOT/z['output']['path'])
  if z.get('events'):assert pin(z['events']['path'])==z['events']
  for k in ([o] if o.get('sigma') else [])+([o['full_key']] if o.get('full_key') else []):
   pp=physical(x['model'],x['ct'],k['sigma'],k['h'],k['plaintext']);cells+=sum(map(len,pp));counts['full_keys']+=1
   if x.get('crib'):assert all(a<0 or a==b for cr,pt in zip(x['crib'],pp) for a,b in zip(cr,pt))
  for row in o.get('survivors',[]):
   for k in row['keys']:
    if x.get('undo_mutant'):continue
    pp=decode(x['model'],x['ct'],k);assert all(p[:len(row['prefix'])]==row['prefix'] for p in pp[:3]);counts['tree_enumerated_keys']+=1;cells+=sum(map(len,pp))
  for k in o.get('keysets',[]):
   pp=decode(x['model'],x['ct'],k);counts['A_enumerated_keys']+=1;cells+=sum(map(len,pp))
 tail=R/'TAIL_R1198.jsonl'
 if tail.exists():
  for line in tail.read_text().splitlines():
   row=read_row=json.loads(line);a=read(ROOT/row['plant']['answer']['path']);assert pin(row['plant']['answer']['path'])==row['plant']['answer'];pp=physical(a['model'],a['ciphertext'],a['sigma'],a['h'],a['plaintext']);counts['fresh_tail_planted_keys']+=1;cells+=sum(map(len,pp))
 for p in read(R/'PINS1198.json')['files']:assert pin(p['path'])==p,p['path']
 for b in read(R/'SOURCES1198.json')['books']:
  for k in ('raw','normalized'):assert pin(b[k]['path'])==b[k]
 f=R/'FREEZE1198.json'
 if f.exists():
  for p in read(f)['code']+[read(f)['binary']]:assert pin(p['path'])==p,p['path']
 dev=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets']
 for p in dev:
  for ent in (p['packet']['answer'],p['packet']['input'],p['null']):assert pin(ent['path'])==ent
 write(R/'REPLAY1198.json',dict(status='PASS',counts=dict(counts),emitted_cells=cells,seals=seals,historical_and_frozen_pins_match=True,scope='Tree scheduling keys are physically replayed using independent literal charts. Deliberately broken undo-mutant keys are excluded from validity claims. All actual inputs, outputs and node event streams match their original seals.'))
 clock('audit_complete',seals=seals,cells=cells)
if __name__=='__main__':main()

"""Replay each returned puzzle key using literal independent physical charts."""
from ct1195_common import *
from ct1195_controls import physical

def main():
 clock('audit_start');full=enum=cells=0;statuses=collections.Counter();rows=[]
 for sp in sorted((G/'seals').glob('SEAL_*.json')):
  s=read(sp);assert pin(s['input']['path'])==s['input'];x=read(ROOT/s['input']['path']);o=None
  if s['output']:
   assert pin(s['output']['path'])==s['output']
   try:o=read(ROOT/s['output']['path'])
   except json.JSONDecodeError:
    assert s['monitor']['reason']!='EXIT';statuses['INCOMPLETE_CAPPED_OUTPUT']+=1;rows.append(dict(seal=pin(sp),has_output=False,full=False,enumerated=0));continue
   statuses[o['status']]+=1
   if o.get('sigma'):
    pt=physical(x['model'],x['ct'],o['sigma'],o['h'],o['plaintext']);full+=1;cells+=sum(map(len,pt))
    if x.get('crib'):assert all(c<0 or c==a for cr,pr in zip(x['crib'],pt) for c,a in zip(cr,pr))
   for k in o.get('keysets',[]):
    sig,h=k.split('|');sig=list(map(int,sig.rstrip(',').split(',')));h=list(map(int,h));pt=physical(x['model'],x['ct'],sig,h);enum+=1;cells+=sum(map(len,pt))
    if x.get('crib'):assert all(c<0 or c==a for cr,pr in zip(x['crib'],pt) for c,a in zip(cr,pr))
  rows.append(dict(seal=pin(sp),has_output=o is not None,full=bool(o and o.get('sigma')),enumerated=len(o.get('keysets',[])) if o else 0))
 for p in read(R/'PINS1195.json')['files']:assert pin(p['path'])==p
 dev=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets']
 for packet in dev:
  for ent in [packet['packet']['answer'],packet['packet']['input'],packet['null']]:assert pin(ent['path'])==ent
 for b in read(R/'SOURCES1195.json')['books']:
  for k in ('raw','normalized'):assert pin(b[k]['path'])==b[k]
 f=R/'FREEZE1195.json'
 if f.exists():
  for p in read(f)['code']:assert pin(p['path'])==p
 pairs=[]
 if (R/'MENU_POWER1195.json').exists():
  for row in read(R/'MENU_POWER1195.json')['rows']:
   if row['result']['status']!='SAT':continue
   a=read(ROOT/row['planted']['path']);o=read(ROOT/row['result']['output']['path']);physical(a['model'],a['ciphertext'],a['sigma'],a['h'],a['plaintext']);physical(a['model'],a['ciphertext'],o['sigma'],o['h'],o['plaintext']);correct=sum(x==y for x,y in zip(sum(a['plaintext'],[]),sum(o['plaintext'],[])));pairs.append(dict(case=row['case'],language=row['language'],planted=row['planted'],recovered=row['result']['output'],correct=correct,residuals=1027-correct,both_legal_keys_reencrypt_identical_packet=True))
 out=G/'outputs/REPLAY_ROWS1195.json';write(out,rows);write(R/'REPLAY1195.json',dict(status='PASS',full_keys=full,enumerated_keys=enum,emitted_cells=cells,seals=len(rows),native_status_counts=dict(statuses),rows=pin(out),historical_and_frozen_pins_match=True,exposed_development_packet_pins_match=True,paired_equivalence=pairs,method='Literal digit-sum rank and exponent/body chart, public reset overwrite, reusable letter bits; no production search or physical chart helper. Tiny puzzles use their supplied public maps.'))
 clock('audit_complete',full=full,enum=enum,cells=cells)
if __name__=='__main__':main()

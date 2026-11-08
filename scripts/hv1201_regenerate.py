"""Replay every owned synthetic plant from public-book offsets and fixed seeds."""
from hv1201_model import *
from hv1201_sources import source_packet
if __name__=='__main__':
 clock('synthetic_input_regeneration');rows=[]
 for p in sorted((G/'answers').glob('*.json')):
  a=read(p);c=config(a['config']['variant']);k,s=draw(c,a['seed']);pt,prov=source_packet(a['language'],a['seed'],mode=c['variant']if c['variant']in('A26','A30')else'A27',book=a['book']);ct=encode(c,k,s,pt)
  assert (k,s,pt,ct,prov)==(a['key'],a['sigma'],a['plaintext'],a['ct'],a['provenance']),p
  rows.append(dict(answer=pin(p),seed=a['seed'],language=a['language'],book=a['book'],all_input_fields_equal=True))
 write(R/'REGENERATION1201.json',dict(status='PASS',plants=len(rows),rows=rows,Eye_bytes_read=False,scope='Own synthetic inputs only; no solver is relaunched and no historical1199answer is read.'))

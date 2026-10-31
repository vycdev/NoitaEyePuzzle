"""The packet adapter used by control rehearsal and delivery validation."""
from stages763 import *
def validate_packet(q,r,parents,recount=False):
 assert all(q[k]==r[k]for k in('trial','id','stage','language','source_hash','packet_hash','w'))
 chars=0
 if q['control']:
  parent=parents[q['trial']];assert q['parent_hash']==parent['packet_hash']==r['parent_hash'];assert q['packet_hash']==digest([q['trial'],q['id'],q['stage'],q['parent_hash'],q['S']]);assert canon(ownnull(parent))==canon(q)
 else:
  assert q['key_hash']==digest(q['key'])and q['source_hash']==digest(q['pt']);assert q['packet_hash']==digest([q['trial'],q['id'],q['stage'],q['key_hash'],q['source_hash'],q['S']]);chars=physical(q)
 if recount:
  assert canon(measured(q))==canon(r);independent=slow_rank(q['S']);assert all(r[k]==v for k,v in independent.items());assert canon(short(q['S']))==canon(short_slow(q['S']))
 return chars

"""Delivery-only independent recount; never changes a measurement or label."""
from common872 import *
from verify872 import verify_packet
from stage1_872 import source_transport
from reduce872 import tables

def run(kind):
 clock('recount_'+kind+'_before');checked=collections.Counter();corners=collections.Counter();fields=0;transport=0;tables_checked=0
 for stage in ['rehearsal','pilot','main']:
  folder=G/(stage+'_'+kind);seen=collections.Counter()
  for line in(folder/'packets.jsonl').open():
   p=json.loads(line);r=p['row'];balance=r.get('language','parity_'+str(r['trial']%2));tag=(stage,r['arm'],balance);take=seen[tag]<8 or r['CMm5'];seen[tag]+=1
   if not take:continue
   fields+=verify_packet(p);checked['/'.join(tag)]+=1;corners[stage]+=int(r['CMm5'])
   if p.get('proof')and p['proof'].get('machine')=='I_ARC':
    q=p['proof'];h,g=source_transport(q['source']['pt'],q['key']);assert g==r['gap_counts'][:3]
    if'alignment_correction'in r:assert abs(r['alignment_correction']-(2*g[0]+g[1]-2*h[0]-h[1]))<1e-10
    A=len(q['key']['read']);assert 2*h[0]+h[1]>=1000*(4*A-83)/A**2-1e-10;transport+=1
  saved=[json.loads(l)for l in(folder/'rows.jsonl').open()];fresh=tables(saved);assert fresh==read(D/f'{stage.upper()}_{kind}.json');tables_checked+=1
 write(D/f'RECOUNT_{kind}.json',dict(status='PASS',packets=sum(checked.values()),counts=dict(checked),corners=dict(corners),independent_fields=fields,source_transport_recounts=transport,tables_rebuilt=tables_checked,separate_decoder=True,separate_detector=True,separate_BFS=True,separate_uncapped_cycle_traversal=True,balanced_rule='8EN+8FI for text cells;8even+8odd trial IDs for no-source cells; every fresh CMm5 corner in addition. Rehearsals have only8 total, all recounted.'))
 checkpoint('recount_'+kind+'_complete',packets=sum(checked.values()),fields=fields,transport=transport)

if __name__=='__main__':run(sys.argv[1])

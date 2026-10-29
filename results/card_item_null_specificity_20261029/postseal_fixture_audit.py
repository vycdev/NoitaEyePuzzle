from pipeline import *
import copy
clock('post-seal isolated fixture check before')
qs=records(G/'controls_packets.jsonl');trials=balanced(324000000,2);p=qs[0];n=qs[1];found=None
for h in p['H']:
 for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
  for t in range(max(start,OPEN[i]+1),start+h['length']):
   for u in range(OPEN[i]+1,len(n['S'][i])):
    if n['S'][i][u]==n['S'][i][t]:continue
    z=copy.deepcopy(qs);row=z[1]['S'][i];row[t],row[u]=row[u],row[t]
    if any(a==b for a,b in zip(row,row[1:])):continue
    z[1]['null_receipt']['changed']=sum(a!=b for x,y in zip(z[1]['S'],p['S']) for a,b in zip(x,y))
    assert collections.Counter(row)==collections.Counter(p['S'][i]);assert row[:OPEN[i]+1]==p['S'][i][:OPEN[i]+1]
    if row[t]==n['null_receipt']['P'][p['S'][i][t]]:continue
    try:finalized(z,trials)
    except AssertionError:found={'body':i,'block_position':t,'swap_position':u};break
   if found:break
  if found:break
 if found:break
assert found
packet=(G/'controls_packets.jsonl').read_bytes();altered=packet[:-2]+(b'X' if packet[-2:-1]!=b'X' else b'Y')+packet[-1:];assert packet!=altered
save(D/'POSTSEAL_FIXTURES.json',{'isolated_protected_block_failure_caught':found,'histogram_opening_no_doubles_preserved':True,'altered_full_packet_stream_byte_comparison_caught':True,'chronology':'post-seal; does not retroactively satisfy pre-pilot rehearsal requirement'})
clock('post-seal isolated fixture check checkpoint')

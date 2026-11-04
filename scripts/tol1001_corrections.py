"""Group the frozen engine's physical crib corrections by forced reset path.

This is output formatting only: no search, budget, witness selection or native
stream changes. Full keys/texts remain in ignored authenticated packets.
"""
from tol1001_common import *
from tol1001_recount import parse_input

def main():
 clock('stage5_correction_format_before');calls=[json.loads(x)for x in(G/'calls1001.jsonl').read_text().splitlines()];packets=[];physical=canonical=0;shared=[]
 for s in calls:
  if s['fault'] or not(s['e']or s['orth']):continue
  d=parse_input(G/'inputs'/(s['name']+'.in'),False)
  for k,h in enumerate([json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()][:-1]):
   groups={}
   for b,t,expected,actual,paid in h['corrections']:
    key=(t,tuple(d['ct'][b][:t+1]),expected,actual,paid)
    groups.setdefault(key,[]).append([b,t])
   cc=[]
   for (t,prefix,expected,actual,paid),coords in groups.items():
    cc.append(dict(coordinates=coords,supplied=expected,recovered=actual,paid_cost=paid,forced_reset_path_sha256=digest(prefix)))
   cc.sort(key=lambda x:x['coordinates'][0]);physical+=len(h['corrections']);canonical+=len(cc)
   row=dict(call=s['name'],witness=k,A=s['A'],full_key=dict(w=h['w'],q=h['q']),complete_decryption=h['text'],path_cost_totals=h['errors'],physical_corrections=h['corrections'],corrected_crib_positions=cc,native_output_sha256=s['output_sha256']);packets.append(row)
   if s['name'].startswith('C2_shared_'):
    assert len(cc)==1 and len(cc[0]['coordinates'])==3 and h['errors']==[1,1,1]
    shared.append(dict(call=s['name'],corrected_crib_positions=cc,path_cost_totals=h['errors']))
 p=G/'CORRECTED_WITNESSES1001.json';write(p,packets)
 write(R/'CORRECTION_FORMAT1001.json',dict(format='All indices zero-based. Each corrected position groups every participating body coordinate on the same forced ciphertext-prefix/reset path, with the same supplied/recovered letter and cost. Different proposed letters at the same physical path remain distinct corrections. Per-body budget totals are inherited and unchanged; never pool or sum them across bodies.',packet_path=str(p.relative_to(ROOT)),packet_sha256=sha(p),bytes=p.stat().st_size,witnesses=len(packets),physical_correction_coordinates=physical,canonical_corrected_positions=canonical,shared_control_receipts=shared,native_outputs_preserved=True,search_calls_added=0,gate_grades_unchanged=True))
 clock('stage5_correction_format_checkpoint',witnesses=len(packets),canonical_positions=canonical)
if __name__=='__main__':main()

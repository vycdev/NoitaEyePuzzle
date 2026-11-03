"""Request every field/range candidate and the freshly resolved anchor bindings."""
import json
from common import *
def main():
 c=load_census('october');by={}
 for r in c['accesses']+c['range_copy_candidates']:
  if r['base_class'] in ('GAME','UNKNOWN'):by.setdefault(r['function'],int(r['address'],16))
 for f in [0x5a8d40,0x4371e0,0x5bc6d0,0x97ac70,0x97ac90,0x5bbff0]:by.setdefault(hex(f),f)
 for phase in ['references','parameters']:
  p=GEN/(phase+'_checkpoint.json')
  if not p.exists():continue
  cp=json.loads(p.read_text())
  for r in cp.get('named_anchor_bindings',[]):
   for ref in r['references']:
    if ref['function']!='UNKNOWN':by.setdefault(hex(int(ref['function'],16)),int(ref['from'],16))
  for ref in cp.get('anchor_global_refs',{}).get('0xe41138',[]):
   if ref['function']!='UNKNOWN':by.setdefault(hex(int(ref['function'],16)),int(ref['from'],16))
 for r in c['singleton_accesses']:
  if r['kind']=='ZERO':by.setdefault(r['function'],int(r['address'],16))
 excluded=[]
 for f in [0x5a7c20]:
  if hex(f) in by:excluded.append(dict(function=hex(f),reason='Do not export the packed Eye-message initializer.'));del by[hex(f)]
 (GEN/'review_requests.txt').write_text('\n'.join(hex(site)+' '+f for f,site in sorted(by.items(),key=lambda r:int(r[0],16)))+'\n')
 sites=sorted({int(r['address'],16) for r in c['accesses']+c['range_copy_candidates'] if r['base_class'] in ('GAME','UNKNOWN') and int(r['function'],16)!=0x5a7c20})
 (GEN/'review_sites.txt').write_text('\n'.join(hex(s) for s in sites)+'\n')
 dump(OUT/'REVIEW_REQUESTS.json',dict(functions=len(by),requests=[dict(site=hex(site),capstone_owner=f) for f,site in sorted(by.items(),key=lambda r:int(r[0],16))],excluded_message_array_functions=excluded,known_observational_type_seeds=['pinned singleton pointer slot','pinned singleton getter return','pinned constructor this/return'],type_name_is_not_RTTI=True))
 print('Ghidra review function requests',len(by),flush=True)
if __name__=='__main__':main()

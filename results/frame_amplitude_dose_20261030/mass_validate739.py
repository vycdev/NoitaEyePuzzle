from analysis739 import *
from second739 import verify
clock('mass_independent_validation_before');p=G/'mass_packets.jsonl';node('mass_export739.cjs',p,timeout=clock('mass_export_before'));chars=0;cases=[]
for q in rows(p):
 chars+=verify(q);g=gaps(q['S']);e=q['expected'];assert [g[k] for k in ('O','V','Omega')]==[e[k] for k in ('O','V','Omega')]
 for j,pair in enumerate(e['replicas']):
  gg=gaps(q['S'][9*j:9*j+9]);assert [gg['O'],gg['V']]==pair
 assert (g['Omega']<.2)==e['below'];cases.append(dict(id=q['id'],trial=q['trial'],A=q['key'].get('A',len(q['key'].get('read',[]))),Omega=g['Omega']))
 if len(cases)%64==0:clock('mass_physical_keys_'+str(len(cases)))
save('MASS_PHYSICAL_VALIDATION.json',dict(status='PASS',keys=len(cases),iid_nine_body_replicas_per_key=16,independent_physical_characters=chars,all_original_mass_outputs_reencrypted_and_decoded=True,all_per_replica_raw_counts_match=True,cases=cases,bulk=pin(p),methods='Frozen second739 scatter codec and second599 reference decoder; frozen producers replay original RNG/key/codec. New driver is delivery orchestration only.'));clock('mass_independent_validation_checkpoint')

"""Freeze the final serializer and source provenance before any pilot plant."""
from m76_1025_helpers import *
clock('stage1_final_preflight')
if (G/'SEAL_control_A30_all_letters.json').exists():
 call=read(G/'SEAL_control_A30_all_letters.json');assert sha(call['output']['path'])==call['output']['sha256'];rows=[json.loads(s)for s in Path(call['output']['path']).read_text().splitlines()]
else:rows,call=run('control_A30_all_letters',dict(n=83,a=30,ct=[[0,1]],cr=[[]]),kind=0,width=65536,depth=1,cap=30)
assert call['status']=='FRONTIER' and rows[0]['retained']==30
assert {p[0]for p in rows[0]['prefixes']}=={chr(97+a)for a in range(30)}
write(R/'SERIALIZER_SUPPLEMENT1025.json',dict(status='FROZEN_BEFORE_PILOT_PLANTS',old_build=pin(G/'BUILD_V1_1025.json'),old_binary=pin(G/'grow_v1'),new_build=pin(R/'BUILD1025.json'),new_binary=pin(G/'grow'),change='Serialized logical letters use ASCII97..126 rather than65..94, avoiding JSON backslash at Finnish letter27. Search scores, legality and lexical order are unchanged. All12 complete sets and both full-size curves repeated; explicit30-letter JSON control passes.',all_letters_call=call,repeated_controls=pin(R/'CONTROLS1025.json')))
inv=audit('prepilot');reservation=read(R/'RESERVATIONS1025.json');selected=reservation['new_books'];ids=set(inv['ids']);hashes=set(inv['hashes'])
# An inherited prior-used list is only a reflection if it repeats this task's own
# pushed reservation. Actual source/book descriptor collisions remain forbidden.
actual=[r for r in inv['book_descriptors']if r['book']in {b['book']for b in selected}]
collisions=[b['book']for b in selected if b['book']in ids];hash_collisions=[b['book']for b in selected if any(b[k]in hashes for k in ['raw_sha256','normalized_sha256','collapsed_sha256','token_collapsed_sha256'])]
# Stop rather than automatically explaining away an unexpected reflection.
assert not collisions and not hash_collisions and not actual,('freshness collision',collisions,hash_collisions,actual)
write(R/'FRESHNESS_PREPILOT1025.json',dict(status='PASS',manifests=len(inv['files']),explicit_id_fields=len(inv['explicit_id_fields']),ids=collisions,hashes=hash_collisions,actual_source_descriptors=actual,inventory=pin(G/'reservation_inventory_prepilot.json')))
write(R/'PILOT_FREEZE1025.json',dict(status='FROZEN_BEFORE_PLANTS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),proposals=pin(R/'PROPOSALS1025.json'),build=pin(R/'BUILD1025.json'),serializer=pin(R/'SERIALIZER_SUPPLEMENT1025.json'),freshness=pin(R/'FRESHNESS_PREPILOT1025.json'),reservations=pin(R/'RESERVATIONS1025.json'),pilot_books=[b for b in selected if b['role']=='pilot'],seeds=dict(source='1025100000+i',key='1025200000+i',null='1025300000+i'),calls='four plant/four null supplied-prefix diagnostics first; four plant/four null no-crib growth calls, width8192 depth32 cap240seconds. All growth outputs sealed before truth-rank grading. No fit on Eye or historical Eye menu entries.'))
clock('stage1_pilot_freeze_complete')

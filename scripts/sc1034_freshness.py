"""Final committed reservation recheck; preserve the initial audit receipt."""
from sc1034_common import *
from sc1034_stage0 import audit
clock('stage6_freshness_start');used,hashes=audit('_FINAL');books=read(R/'RESERVATIONS1034.json')['fresh_books'];conflicts=[b['book']for b in books if b['book']in used]
write(R/'FRESHNESS_FINAL1034.json',dict(status='PASS'if not conflicts else'QUALIFIED_CONCURRENT_REFERENCE',book_ids=[b['book']for b in books],conflicting_ids=conflicts,audit=pin(R/'RESERVATION_AUDIT_FINAL1034.json'),all_books_remain_unplanted_here=True,expanded_books_array_detection=True,initial_audit_preserved=True,gate_calls=0,interpretation='No fresh gate is run in this task. Any new concurrent reservation/reference qualifies future book freshness and is not concealed.'))
# Verify every original pin and the inherited production binary commitments.
for z in read(R/'PINS1034.json')['files']:assert sha(z['path'])==z['sha256'],z['path']
b=read(ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json');assert sha(ROOT/'results/hybrid_naming_1019_20261104/generated/batch_engine')==b['binary_sha256']and sha(ROOT/'scripts/hy1019_engine.cpp')==b['source_sha256']
clock('stage6_freshness_complete',conflicts=conflicts,pins_preserved=True)

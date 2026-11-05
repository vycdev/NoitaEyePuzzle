"""Final committed metadata delta; uses the pre-discovery exclusion filter."""
from rd1039_common import *
clock('closeout_freshness_before')
subprocess.run(['git','fetch','origin','main'],check=True)
# Reuse only the already reviewed finite metadata audit, without rerunning pins,
# generating books, replacing historical inventories, or touching another task.
source=(ROOT/'scripts/rd1039_stage0.py').read_text()
code=source[source.index("excluded=['joint_long_964'"):source.index("write(G/'reservation_inventory.json'")]
# Include newly pushed task reservations as well as the requested historical
# range. The only expansion is finite top-level committed metadata, with the
# same hard namespace exclusions applied before discovery.
code=code.replace("safe=[p for p in tracked if any(re.search(r'(?<!\\d)'+str(s)+r'(?!\\d)',p) for s in steps)\n              and not re.search", "safe=[p for p in tracked if not re.search")
ctx=dict(globals());exec(compile(code,'rd1039_finalfreshness_audit','exec'),ctx)
write(G/'final_reservation_inventory.json',dict(heads=ctx['heads'],files=ctx['inventory'],
      explicit_id_fields=ctx['fields'],book_descriptors=ctx['mentions']))
chosen={56900,56902,56903,56904}
used=[s for s in ctx['fields'] if s['field'].rsplit('/',1)[-1].lower()=='used_ids' and chosen.intersection(s['ids'])]
assert not used,used
mentions=[s for s in ctx['mentions'] if s['book'] in chosen]
write(R/'FRESHNESS_FINAL1039.json',dict(status='PASS_RESERVED_UNPLANTED',
      head_refs=ctx['heads'],metadata_file_ref_records=len(ctx['inventory']),unique_metadata_blobs=len(ctx['blobs']),
      historical_coverage=sorted(ctx['coverage']),selected_book_mentions=mentions,selected_actual_used_ids_conflicts=used,
      reserved_gate_books=sorted(chosen),gate_plants_generated=0,gate_calls=0,
      inventory=pin(G/'final_reservation_inventory.json'),
      scope='All finite top-level committed source/reservation/protocol metadata plus used_ids fields, including newly pushed tasks. Protected namespace exclusions are applied in Git pathspecs before listing. No book text or scientific ciphertext packet read.'))
clock('closeout_freshness_complete',metadata_records=len(ctx['inventory']),unique_metadata=len(ctx['blobs']))

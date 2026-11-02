from common870 import *
paths=[
 'AGENTS.md',
 'results/repeat_map_20261029/EYE_REPEAT_MAP.json',
 'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json',
 'results/eye_return_ties_20261030/SITES.json',
 'results/coded_reader_cover_20261030/EYE_GAPS.json',
 'results/k0_lawful_support_parity_20261102/law866.py',
 'results/k0_lawful_support_parity_20261102/adapter866.py',
 'results/k0_lawful_support_parity_20261102/cohort866.py',
 'results/k0_lawful_support_parity_20261102/decoder866.py',
 'results/arc_parity_20261101/adapter788.py',
 'results/arc_family_20261031/adapter787.py',
 'results/eye_map_source_20261030/machine740.cjs',
 'results/eye_map_source_20261030/generated/closure/vendor/results/marathon31_delayed_commit_20261030/tc109.cjs',
 'results/eye_map_source_20261030/generated/closure/vendor/results/marathon31_delayed_commit_20261030/core.cjs',
 'results/eye_map_source_20261030/generated/books.json']
current={p:dict(sha256=filehash(ROOT/p),bytes=(ROOT/p).stat().st_size) for p in paths}
if (D/'INPUT_PINS.json').exists():assert read(D/'INPUT_PINS.json')['files']==current,'historical/input pin changed'
write(D/'INPUT_PINS.json',dict(files=current,raw_Eye_reads=0,Eye_target_values_only_four_named_receipts_after_scope_repair=True));checkpoint('pins_checked',files=len(paths))

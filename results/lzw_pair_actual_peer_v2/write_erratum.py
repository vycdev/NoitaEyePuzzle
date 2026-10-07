import json
from pathlib import Path
p=Path('results/lzw_pair_actual_peer_v2')
obj={
  'record_type':'metadata_erratum',
  'scope':'Metadata correction only; no source, result, STARTED, execution record, input, or numeric output was changed or re-executed.',
  'directory_protocol':'lzw_pair_actual_peer_v2',
  'inherited_embedded_protocol_label':'lzw_pair_actual_peer_v1',
  'affected_files':{
    'screen.py':{'sha256':'ef949b47b82c51d11bd12754896b6585c60b6c59b68f46a62ffd7f00ce92a6be','note':'Driver output metadata contains inherited v1 protocol string.'},
    'ACTUAL_RESULT.json':{'sha256':'6e5106e6159c0fb866f7a85459fda3199a9e8b702c54102d0de568d004fc14ca','note':'Saved result metadata contains inherited v1 protocol string.'}
  },
  'interpretation':'Directory identity, STARTED.json, EXECUTION.json, peer comparison, and COMPLETION.json identify this run as v2. The v1 string is a copied metadata label only and has no effect on calculations, input selection, pair positions, or conclusions.',
  'assumption_clarification':'The earlier synthetic proof omitted explicit no-freeze wording. The v2 STARTED scope explicitly requires one new dictionary phrase append after every nonterminal greedy phrase output and forbids full-table freeze/suppression, clear, reset, deletion, code reuse, and within-body relabeling. Those mandatory-append conditions are required by the adjacent-pair theorem.',
  'created_utc':'2026-10-07'
}
with (p/'METADATA_ERRATUM.json').open('x',encoding='utf-8',newline='\n') as f:
  json.dump(obj,f,indent=2,sort_keys=True); f.write('\n')
print('saved METADATA_ERRATUM.json')

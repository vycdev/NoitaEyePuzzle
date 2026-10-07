import json
from pathlib import Path
own = json.loads(Path('results/lzw_pair_actual_peer_v2/ACTUAL_RESULT.json').read_text(encoding='utf-8'))
peer = json.loads(Path('results/lzw_pair_root_v1/ACTUAL_RESULT.json').read_text(encoding='utf-8'))
print(json.dumps({
  'own_top_keys': sorted(own),
  'peer_top_keys': sorted(peer),
  'own_directions': {d: sorted(v) for d,v in own['directions'].items()},
  'peer_directions': ({d: sorted(v) for d,v in peer['directions'].items()} if isinstance(peer.get('directions'), dict) else None),
  'peer_type': type(peer).__name__
}, sort_keys=True))

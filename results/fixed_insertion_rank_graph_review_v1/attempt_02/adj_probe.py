import json
from pathlib import Path
p=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_rank_graph_v3')
c=json.loads((p/'controls.json').read_text(encoding='utf-8-sig'))
for x in c[:2]: print(x['seed'],len(x['vertices']),len(x['adjacency_hex']),len(bytes.fromhex(x['adjacency_hex'])),x['adjacency_hex'][:50],len(x['edge_certificates']))

import json
from pathlib import Path
p=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_rank_graph_v3')
c=json.loads((p/'controls.json').read_text(encoding='utf-8-sig'))
for x in c[:2]: print(x['seed'],len(x['vertices']),type(x['adjacency_hex']).__name__,len(x['adjacency_hex']),type(x['adjacency_hex'][0]).__name__,x['adjacency_hex'][0][:50],len(x['edge_certificates']))

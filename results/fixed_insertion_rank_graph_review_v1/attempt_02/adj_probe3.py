import json
from pathlib import Path
c=json.loads((Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_rank_graph_v3')/'controls.json').read_text(encoding='utf-8-sig'))
for x in [c[0],c[1],c[6]]: print(x['seed'],len(x['vertices']),len(x['adjacency_hex'][0]),len(bytes.fromhex(x['adjacency_hex'][0])),sum(int(row,16).bit_count() for row in x['adjacency_hex']))

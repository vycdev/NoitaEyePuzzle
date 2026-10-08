import json
from pathlib import Path
c=json.loads((Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_rank_graph_v3')/'controls.json').read_text(encoding='utf-8-sig'))[6]
for k in ['initial_deck','rank_key','plaintext_bodies','ciphertext_bodies','true_event_ranks','vertices']:
 v=c.get(k);print(k,type(v).__name__, (None if v is None else len(v) if hasattr(v,'__len__') else 'scalar'), repr(v)[:160] if k in ['initial_deck','rank_key'] else '')

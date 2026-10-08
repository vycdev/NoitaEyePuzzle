import json
from pathlib import Path
p=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_rank_graph_v3')
c=json.loads((p/'controls.json').read_text(encoding='utf-8-sig'))[0]
e=c['vertices'][0]['events'][0]; b=e['body'];t=e['time']; label=e['cipher_label']; cb=c['ciphertext_bodies'][b]
print('ref',e,'bodylen',len(cb),'cipher_at_time',cb[t] if t<len(cb) else None,'cipher_before',cb[t-1] if t else None)
print('true_rank_at_time',c['true_event_ranks'][b][t] if t<len(cb) else None,'true_rank_before',c['true_event_ranks'][b][t-1] if t else None)

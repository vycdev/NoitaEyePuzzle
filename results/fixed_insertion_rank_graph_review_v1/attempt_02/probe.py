import json
from pathlib import Path
root=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_rank_graph_v3')
for name in ['controls.json','REPORT.json','STARTED.json','EXECUTION.json']:
    value=json.loads((root/name).read_text(encoding='utf-8-sig'))
    if isinstance(value,dict): print(name,'dict',list(value.keys()))
    elif isinstance(value,list): print(name,'list',len(value),'firsttype',type(value[0]).__name__ if value else None,'firstkeys',list(value[0]) if value and isinstance(value[0],dict) else None)
    else: print(name,type(value).__name__)
text=(root/'SUMMARY.md').read_text(encoding='utf-8-sig')
print('SUMMARY.md chars',len(text),'first_lines',repr('\n'.join(text.splitlines()[:10])))
controls=json.loads((root/'controls.json').read_text(encoding='utf-8-sig'))
for i,c in enumerate(controls):
 print('CONTROL',i,{k:c.get(k) for k in ['kind','seed','N','k','alphabet_size','body_count','body_lengths','total_body_events','eligible_event_count','deduplicated_row_count','edge_count','clique_lower_bound','clique_le_m']},'vertexkeys',list(c['vertices'][0]) if c.get('vertices') and isinstance(c['vertices'][0],dict) else None,'edgecert_type',type(c['edge_certificates']).__name__,'edgecert_count',len(c['edge_certificates']))

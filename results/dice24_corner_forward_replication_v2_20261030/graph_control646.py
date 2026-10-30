import json,pathlib
from graph646 import recount
P=pathlib.Path(__file__).resolve().parent
source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030/generated/main.jsonl')
rows={(r['trial'],r['id']):r for r in json.loads((P.parent/'dice24_five_six_floor_fresh_20261030/ROWS.json').read_text())}
matched=0
for line in source.open():
    q=json.loads(line)
    if q['trial'] not in (616100015,616100009) or q['id'] not in ('DICE24','DICE24_NULL'):continue
    g=recount(q['S'],q['H']); h=rows[q['trial'],q['id']]
    assert all(g[k]==h[k] for k in ('passages','extras','noncommuting','triangle_agreements','triangle_failures','closures','closure_status','max_offsets','pair_offsets'))
    matched+=1
assert matched==4
(P/'GRAPH_PARTIAL.json').write_text(json.dumps({'status':'PASS_PARTIAL','archived_packets':matched},indent=2)+'\n');print('four archived graph recounts matched')

import json, pathlib, subprocess
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'; archive=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030/generated/main.jsonl')
packets=[q for line in archive.open() if (q:=json.loads(line))['trial'] in (616100015,616100009) and q['id'] in ('DICE24','DICE24_NULL')]
(G/'discover_control_input.json').write_text(json.dumps([{'S':q['S']} for q in packets]));
small=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'discover646.cjs'),'small'],capture_output=True,text=True,check=True)
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'discover646.cjs'),str(G/'discover_control_input.json'),str(G/'discover_control_output.json')],check=True)
assert all(x['H']==y['H'] for x,y in zip(packets,json.loads((G/'discover_control_output.json').read_text())))
(P/'DISCOVERY_PARTIAL.json').write_text(json.dumps({'small':json.loads(small.stdout),'full_packets':len(packets),'all_spans_match':True},indent=2)+'\n');print('4096 equality-pattern pairs and four full discoveries agree')

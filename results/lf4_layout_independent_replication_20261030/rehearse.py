import json,pathlib,subprocess,sys
import analysis
P=pathlib.Path(__file__).resolve().parent;g=P/'generated';d=g/'rehearsal';d.mkdir(exist_ok=False)
rows=[json.loads(x) for x in (g/'fixture.jsonl').read_text().splitlines()]
# Real serialized validation rejection feeds the same renderer.
bad=rows[:];bad[-1]=bad[0];(d/'invalid.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in bad))
p=subprocess.run(['node',str(P/'validate.cjs'),str(d/'invalid.jsonl'),'4','359000000'],capture_output=True,text=True)
assert p.returncode!=0
(d/'invalid_report.md').write_text(analysis.render({'reason':'duplicate serialized row rejected'},'INVALID'))
analysis.run(g/'fixture.jsonl',d/'valid',4,359000000,'fixture')
# Explicit artificial rational score fixture; passed through the production summary and renderer.
x=json.loads((d/'valid/scores.json').read_text());
for row in x:
 if not row['null']:
  ratio=([1,4] if row['truth']=='LF4' else ([1,2] if row['cell']!='depth' else ([1,1] if row['index']<2 else [0,1])))
  row['measure']['E8']=ratio
s=analysis.summary(x,'pilot'); assert not s['pass'];(d/'stop_report.md').write_text(analysis.render(s,'PILOT_STOP'))
(d/'pass_report.md').write_text(analysis.render(s,'PILOT_PASS'))
for status in ['RUNTIME_STOP','LAYOUT_SENSITIVE','NOT_ESTABLISHED']:(d/(status+'.md')).write_text(analysis.render(s,status))
print(json.dumps({'serialized_invalid_rejected':True,'valid_serialized_rebuilt':True,'rational_fixture':'artificial, not physical','stop_pass_and_main_routes':True}))

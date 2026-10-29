import json,time
from pathlib import Path
from structure import detect,counters
p=Path(__file__).parent;rows=[json.loads(s) for s in (p/'generated/saved8.jsonl').read_text().splitlines()]
t=time.monotonic();out=[]
for q in rows:
    H=detect(q['S'])
    assert H==q['H'],(q['trial'],len(H),len(q['H']))
    out.append({'trial':q['trial'],'structure':counters(q['S'],H)})
(p/'STRUCTURE_PRECHECK.json').write_text(json.dumps({'status':'PASS','saved_packets':len(out),'seconds':time.monotonic()-t,'rows':out},indent=2)+'\n')
print('saved structure',len(out),'seconds',time.monotonic()-t)

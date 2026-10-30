import json,pathlib
from discovery678 import discover,triangle
D=pathlib.Path(__file__).resolve().parent
f=json.loads((D/'generated/discovery_fixtures.json').read_text());results=[]
for x in f:
 h=discover(x['S']);assert h==x['H'];score,conflicts=triangle(x['S'],h);assert score==x['n'] and conflicts==0
 results.append({'n':x['n'],'passages':len(h),'triangle_support':score,'conflicts':conflicts})
(D/'DISCOVERY_CONTROLS.json').write_text(json.dumps(results,indent=2)+'\n');print(results)

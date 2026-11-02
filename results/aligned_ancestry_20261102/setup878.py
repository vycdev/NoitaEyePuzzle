from pathlib import Path
import json,datetime
D=Path(__file__).resolve().parent; old=D.parent/'source_returns_20261102'
for stem in ['common','sb','law','census','counter','metrics','codec','decoder','pipeline','recount']:
 s=(old/f'{stem}875.py').read_text().replace('875','878')
 if stem=='common':s=s.replace('2026-11-02T02:47:00+00:00','2026-11-02T04:25:31+00:00')
 (D/f'{stem}878.py').write_text(s)
for name in ['source','observe','census']:(D/'generated'/f'{name}878.dylib').write_bytes((old/'generated'/f'{name}875.dylib').read_bytes())
for stem in ['source_native','detector','independent','census_native']:(D/f'{stem}878.cpp').write_text((old/f'{stem}875.cpp').read_text())
(D/'bridge878.cjs').write_text("'use strict';\nconst readline=require('readline'),K=require('../source_returns_20261102/keys_law875.cjs');\nreadline.createInterface({input:process.stdin,crlfDelay:Infinity}).on('line',s=>{const q=JSON.parse(s);if(q.kind!=='key')throw Error('key only');const b=K.TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},q.A);process.stdout.write(JSON.stringify(K.build(b,q.trial,'K0P'))+'\\n');});\n")
(D/'entry878.py').write_text((old/'entry875.py').read_text().replace('875','878'))
(D/'FRAMES.json').write_text((old/'FRAMES.json').read_text())
(D/'START.json').write_text(json.dumps(dict(start_utc='2026-11-02T04:25:31+00:00',deadline_utc='2026-11-02T07:55:31+00:00',step=878,worker_limit=2,clock='All UTC elapsed charged awake; never-sleep Mac contract'),indent=2)+'\n')

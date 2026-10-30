#!/usr/bin/env python3
import json,collections,sys
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
r=json.loads((R/'generated/rehearsal60.json').read_text());assert len(r)==60 and len({x['id'] for x in r})==60 and all(x['id']==x['truth_id'] for x in r)
w=sum(x['winner'] for x in r);width=collections.Counter(x['width'] for x in r);p=[Fraction(1)]
for x in r:
 q=Fraction(1,x['width']);p=[(p[i] if i<len(p) else 0)*(1-q)+(p[i-1] if i else 0)*q for i in range(len(p)+1)]
result={'rows':len(r),'wins':w,'width2':width[2],'width3':width[3],'chance':str(sum(Fraction(1,x['width']) for x in r)),'inclusive_tail':str(sum(p[w:]))}
assert result=={'rows':60,'wins':40,'width2':56,'width3':4,'chance':'88/3','inclusive_tail':'7786150010478383/1945555039024054272'}
(R/'REHEARSAL_CONSUMER.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
(R/'REHEARSAL_CONSUMER.md').write_text(f"60 identities; {w} wins; widths {width[2]} and {width[3]}; chance {result['chance']}; inclusive tail {result['inclusive_tail']}.\n")
print(json.dumps(result))

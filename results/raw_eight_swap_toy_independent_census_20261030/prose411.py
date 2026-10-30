#!/usr/bin/env python3
import json,pathlib,sys
p=pathlib.Path(sys.argv[1]);d=json.loads((p/'DERIVED.json').read_text());c=json.loads((p/'COMPARISON.json').read_text())
assert len(d)==24 and len({(x['N'],x['A'],x['arm']) for x in d})==24
sizes=[]
for n in (6,7):
 for a in (2,3):
  x=next(x for x in d if x['N']==n and x['A']==a)
  sizes.append(f"N{n}/A{a}: {x['retained']}/{x['candidates']} named keys")
out=f"Observational verdict: {c['status']}; {c['cells']} cells and {c['comparisons']} producer comparisons, maximum absolute difference {c['max_absolute_difference']:.17g}.\n"+'; '.join(sizes)+'.\n'+f"Total key-word-arm draws per engine: {sum(x['draws'] for x in d)}.\n"+'The N6/A2 pilot was exposed before the required seal; this cannot be made a blinded or pre-sealed pilot.\n'
(p/'GENERATED_PROSE.txt').write_text(out)

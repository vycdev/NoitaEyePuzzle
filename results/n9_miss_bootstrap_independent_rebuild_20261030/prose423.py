#!/usr/bin/env python3
import pathlib,json
r=pathlib.Path(__file__).parent; rows=json.loads((r/'generated/own_measurements.json').read_text())['results']; comparison={x['tag']:x for x in json.loads((r/'generated/comparison.json').read_text())}; text=[]
for x in rows:
 if x['options']:
  o=x['options'][0]; text.append(f"{x['tag']}: {x['classification_without_reversal']}, compatible centres {x['compatible_count']}, seed-ball agreement {x['agreement']}/8, selected/planted {o['selected_mass']:.17g}/{o['plant_mass']:.17g}, interval [{o['interval'][0]:.17g}, {o['interval'][1]:.17g}], maximum checked difference {comparison[x['tag']]['max_abs_difference']:.3g}.")
 else:text.append(f"{x['tag']}: DISCOVERY, empty catalogue; normalized masses and interval undefined.")
(r/'generated/numeric_prose.txt').write_text('\n'.join(text)+'\n')

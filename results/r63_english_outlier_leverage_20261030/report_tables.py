import json,pathlib
D=pathlib.Path(__file__).resolve().parent;data=json.loads((D/'TABLES.json').read_text());z=data['tables'];out=['| Coordinate / scope / selection | Deleted book | Allocation q (change) | Allocation band / inside | Equal-book q (change) | Equal-book band / inside |','|---|---:|---:|---|---:|---|']
for key in sorted(z['None']):
 for deleted in ('None','1400','1342','5186','11940','13691','13920','36190','7000','45046'):
  row=z[deleted][key];base=z['None'][key];cells=[]
  for w in ('allocation','equal_book'):
   q=row[w];b=base[w]
   if q is None or q['q'] is None or b is None or b['q'] is None:cells.extend(['undefined','undefined']);continue
   cells.extend([f"{q['q']:.9f} ({q['q']-b['q']:+.9f})",f"{q['band']} / {q['inside']}"])
  out.append('| '+' | '.join([key,deleted]+cells)+' |')
(D/'DELETIONS.md').write_text('\n'.join(out)+'\n')
lines=['| Arm / book / selection | n | below / equal / missing / infinite | 2.5% / median / 97.5% |','|---|---:|---|---|']
for key,v in sorted(data['books'].items()):lines.append(f"| {key} | {v['n']} | {v['below_target']} / {v['ties_target']} / {v['missing']} / {v['infinite']} | {v['q025_median_q975']} |")
(D/'BOOKS.md').write_text('\n'.join(lines)+'\n')

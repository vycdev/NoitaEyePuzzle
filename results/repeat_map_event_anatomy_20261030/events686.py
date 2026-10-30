"""Event inventory and exact-rational threshold report."""
import json,pathlib,collections
from consumer686 import ORDER

def event_inventory(rows):
 events=sorted((r for r in rows if r['E']),key=lambda r:(ORDER.index(r['arm']),r['trial']))
 counts={a:{s:{'n':0,'at_or_below':0,'undefined':0} for s in ('all','en','fi')} for a in ORDER}
 for r in events:
  for s in ('all',r['language']):
   v=counts[r['arm']][s];v['n']+=1
   if r['E8_denominator']==0:v['undefined']+=1
   elif 1000*r['E8_numerator']<=227*r['E8_denominator']:v['at_or_below']+=1
 return {'events':events,'counts':counts}
def render(inv):
 lines=['# Event inventory','', '| Arm | Scope | E | E8 ≤ 227/1000 | E8 undefined |','|---|---|---:|---:|---:|']
 for a in ORDER:
  for s in ('all','en','fi'):
   z=inv['counts'][a][s];lines.append(f"| {a} | {s} | {z['n']} | {z['at_or_below']} | {z['undefined']} |")
 lines+=['','| Trial | Arm | Language / book | R/J/M | S2 | E8 exact | Early hits/opportunities | Next hits/opportunities | Lmax and pair / inclusive positions / lags | Runs ≥13 |','|---:|---|---|---|---:|---|---|---|---|---|']
 for r in inv['events']:
  runs='; '.join(f"{x['pair']} {x['start']}–{x['end']} lag {x['lag_start']}–{x['lag_end']}" for x in r['maximal_runs'] if x['length']>=13) or '—'
  maximum=[x for x in r['maximal_runs'] if x['length']==r['Lmax']]
  maxima=(f"{maximum[0]['pair']} {maximum[0]['start']}–{maximum[0]['end']} lag {maximum[0]['lag_start']}–{maximum[0]['lag_end']} ({len(maximum)} tied)" if maximum else '—')
  lines.append(f"| {r['trial']} | {r['arm']} | {r['language']} / {r['book']} | {r['R']}/{r['J']}/{r['M']} | {r['S2']} | {r['E8_numerator']}/{r['E8_denominator']} | {r['early_hits']}/{r['early_opportunities']} | {r['next_hits']}/{r['next_opportunities']} | {r['Lmax']}: {maxima} | {runs} |")
 return '\n'.join(lines)+'\n'
def write(rows,path):
 path=pathlib.Path(path);path.mkdir(parents=True,exist_ok=True);inv=event_inventory(rows);(path/'EVENTS.json').write_text(json.dumps(inv,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');(path/'EVENTS.md').write_text(render(inv));return inv

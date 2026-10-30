import json,datetime
from census693 import D
from check_full693 import independent_tables,independent_render,independent_resamples,independent_intervals
from paired_q693 import independent as iq,independent_summary as iqs
from analysis693 import ARMS,GATES
G=D/'generated';canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'))
pilot=[json.loads(x) for x in open(G/'pilot_own_rows.jsonl')];pz=independent_tables(pilot)
assert canonical(pz)==canonical(json.load(open(G/'PILOT_TABLES.json')))
assert independent_render(pz)==(G/'PILOT_TABLES.md').read_text()
assert canonical(independent_intervals(independent_resamples(pilot)))==canonical(json.load(open(G/'PILOT_BOOTSTRAP.json')))
rows=[json.loads(x) for x in open(G/'census_rows.jsonl')];z=independent_tables(rows)
assert canonical(z)==canonical(json.load(open(G/'SUMMARY.json')))
b=independent_intervals(independent_resamples(rows));assert canonical(b)==canonical(json.load(open(D/'BOOTSTRAP.json')))==canonical(json.load(open(G/'BOOTSTRAP.json')))
a,m=iq(rows);q=iqs(a,m);assert canonical(q)==canonical(json.load(open(D/'PAIRED_Q.json')))==canonical(json.load(open(G/'PAIRED_Q.json')))
table=(D/'TABLES.md').read_text();assert table.startswith('# Full paired and relaxation tables\n\n'+independent_render(z))
import copy
v=copy.deepcopy(z)
for section in ('cells','books'):
 for scope in v[section].values():
  for x in scope.values():x.pop('Q_failure_patterns');x.pop('Q_eligible_failure_patterns')
assert canonical(v)==canonical(json.load(open(D/'SUMMARY.json')))
header=['scope:'+scope+' / '+arm for scope in ('all','en','fi') for arm in ARMS]
lines=['# Complete Q failure patterns','','Bits from right to left: S2, early occupancy, next occupancy, passage, extra, closure, noncommuting, triangle. All allocated carriers are eligible and defined.','','| Pattern | '+' | '.join(header)+' |','|---|'+'---:|'*15]
for i in range(256):
 k=format(i,'08b');lines.append('| '+' | '.join([k]+[str(z['cells'][s][a]['Q_failure_patterns'][k]) for s in ('all','en','fi') for a in ARMS])+' |')
assert '\n'.join(lines)+'\n'==(D/'PATTERNS.md').read_text()
lines=['# Per-book counts','','The gain lists follow S2, early, next, passage, extra, closure, noncommuting, triangle.','','| Language / book | Arm | n | Eligible | Undefined | Q | C | E | New C by gate | New E by gate |','|---|---|---:|---:|---:|---:|---:|---:|---|---|']
for key in sorted(z['books']):
 for arm in ARMS:
  r=z['books'][key][arm];v=[key,arm]+[r[k] for k in ('allocated','eligible','undefined','Q','C','E')]+['/'.join(str(r['new_C'][g]) for g in GATES),'/'.join(str(r['new_E'][g]) for g in GATES)];lines.append('| '+' | '.join(map(str,v))+' |')
assert '\n'.join(lines)+'\n'==(D/'BOOKS.md').read_text()
result={'status':'PASS','pilot_persisted_json_markdown_and_intervals':'independent equality','full_persisted_json_bootstrap_and_patterns':'independent equality','main_and_book_markdown':'independent equality','supplemental_Q_intervals':'independent equality','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};(D/'DELIVERY_VERIFY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

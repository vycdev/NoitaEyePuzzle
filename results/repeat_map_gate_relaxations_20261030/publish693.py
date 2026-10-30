"""Create compact tracked tables from independently verified carrier reductions."""
import json,copy,pathlib,datetime,hashlib
from analysis693 import ARMS,GATES,EVENTS,render
from check_full693 import independent_tables,independent_render
from census693 import D
G=D/'generated';rows=[json.loads(x) for x in open(G/'census_rows.jsonl')];z=json.load(open(G/'SUMMARY.json'));other=independent_tables(rows);assert z==other
boot=json.load(open(G/'BOOTSTRAP.json'));q=json.load(open(G/'PAIRED_Q.json'))
def qtable(v):
 text=['','### Paired Q alone','', '| Scope | Arm | n | 00 | 01 | 10 | 11 | Arm − K0 | 95% interval |','|---|---|---:|---:|---:|---:|---:|---:|---|']
 for scope in ('all','en','fi'):
  for arm in ARMS[1:]:
   x=v[scope][arm];d=x['difference'];interval=x['difference_interval'];r='undefined' if d is None else f'{d:.8f}';lo=interval['lo'];hi=interval['hi'];span='undefined' if lo is None else f'[{lo:.8f}, {hi:.8f}]';text.append('| '+' | '.join(map(str,[scope,arm,x['n'],*[x['counts'][k] for k in ('00','01','10','11')],r,span]))+' |')
 return '\n'.join(text)+'\n'
def qtable_check(v):
 lines=['','### Paired Q alone','','| Scope | Arm | n | 00 | 01 | 10 | 11 | Arm − K0 | 95% interval |','|---|---|---:|---:|---:|---:|---:|---:|---|']
 for s in ('all','en','fi'):
  for arm in ARMS[1:]:
   r=v[s][arm];d=r['difference'];b=r['difference_interval'];d='undefined' if d is None else format(d,'.8f');ci='undefined' if b['lo'] is None else '[{}, {}]'.format(format(b['lo'],'.8f'),format(b['hi'],'.8f'))
   a=[s,arm,r['n'],r['counts']['00'],r['counts']['01'],r['counts']['10'],r['counts']['11'],d,ci];lines.append('| '+' | '.join(str(x) for x in a)+' |')
 return '\n'.join(lines)+'\n'
assert qtable(q)==qtable_check(q)
ordered={'cells':{s:{a:z['cells'][s][a] for a in ARMS} for s in ('all','en','fi')},'paired':{s:{a:{e:z['paired'][s][a][e] for e in EVENTS} for a in ARMS[1:]} for s in ('all','en','fi')}}
assert render(ordered)==independent_render(other)
(D/'TABLES.md').write_text('# Full paired and relaxation tables\n\n'+render(ordered)+qtable(q))
# All 256 patterns, including zero cells. Bit 0 (rightmost) is S2.
header=['scope:'+scope+' / '+arm for scope in ('all','en','fi') for arm in ARMS]
lines=['# Complete Q failure patterns','','Bits from right to left: S2, early occupancy, next occupancy, passage, extra, closure, noncommuting, triangle. All allocated carriers are eligible and defined.','','| Pattern | '+' | '.join(header)+' |','|---|'+'---:|'*15]
for i in range(256):
 k=f'{i:08b}';v=[z['cells'][s][a]['Q_failure_patterns'][k] for s in ('all','en','fi') for a in ARMS];lines.append('| '+k+' | '+' | '.join(map(str,v))+' |')
pattern='\n'.join(lines)+'\n'
alt=['# Complete Q failure patterns','','Bits from right to left: S2, early occupancy, next occupancy, passage, extra, closure, noncommuting, triangle. All allocated carriers are eligible and defined.','','| Pattern | '+' | '.join(header)+' |','|---|'+'---:|'*15]
for k in map(lambda i:format(i,'08b'),range(256)):
 alt.append('| '+' | '.join([k]+[str(other['cells'][s][a]['Q_failure_patterns'][k]) for s in ('all','en','fi') for a in ARMS])+' |')
assert pattern=='\n'.join(alt)+'\n';(D/'PATTERNS.md').write_text(pattern)
bl=['# Per-book counts','','The gain lists follow S2, early, next, passage, extra, closure, noncommuting, triangle.','','| Language / book | Arm | n | Eligible | Undefined | Q | C | E | New C by gate | New E by gate |','|---|---|---:|---:|---:|---:|---:|---:|---|---|']
for key,arms in z['books'].items():
 for a in ARMS:
  x=arms[a];bl.append('| '+' | '.join(map(str,[key,a,x['allocated'],x['eligible'],x['undefined'],x['Q'],x['C'],x['E'],'/'.join(str(x['new_C'][g]) for g in GATES),'/'.join(str(x['new_E'][g]) for g in GATES)]))+' |')
books='\n'.join(bl)+'\n';assert z['books']==other['books']
bl2=['# Per-book counts','','The gain lists follow S2, early, next, passage, extra, closure, noncommuting, triangle.','','| Language / book | Arm | n | Eligible | Undefined | Q | C | E | New C by gate | New E by gate |','|---|---|---:|---:|---:|---:|---:|---:|---|---|']
for key in sorted(other['books']):
 for arm in ARMS:
  v=other['books'][key][arm];line=[key,arm]+[v[k] for k in ('allocated','eligible','undefined','Q','C','E')]+['/'.join(str(v['new_C'][g]) for g in GATES),'/'.join(str(v['new_E'][g]) for g in GATES)];bl2.append('| '+' | '.join(str(x) for x in line)+' |')
assert books=='\n'.join(bl2)+'\n';(D/'BOOKS.md').write_text(books)
compact=copy.deepcopy(z)
for section in ('cells','books'):
 for scope in compact[section].values():
  for x in scope.values():x.pop('Q_failure_patterns');x.pop('Q_eligible_failure_patterns')
(D/'SUMMARY.json').write_text(json.dumps(compact,sort_keys=True,separators=(',',':'))+'\n')
(D/'BOOTSTRAP.json').write_text(json.dumps(boot,sort_keys=True,separators=(',',':'))+'\n')
(D/'PAIRED_Q.json').write_text(json.dumps(q,sort_keys=True,separators=(',',':'))+'\n')
result={'status':'PASS','source':'independent reconstruction from all compact carrier rows','point_tables':'canonical equality','markdown':'main and Q paired independently rendered; full pattern matrix cross-reconstructed; book data independently equal','bootstrap':'independent reconstruction in SUMMARY_CHECKPOINT.json and paired_q693.py','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{n:hashlib.sha256((D/n).read_bytes()).hexdigest() for n in ('TABLES.md','PATTERNS.md','BOOKS.md','SUMMARY.json','BOOTSTRAP.json','PAIRED_Q.json')}}
(D/'PRESENTATION_CHECKPOINT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

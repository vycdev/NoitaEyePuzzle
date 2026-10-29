import json,time,pathlib,hashlib,sys,collections
sys.dont_write_bytecode=True
import rebuild as r
r.clock('recheck_start');t=time.monotonic()
rows=r.read('main');first=[json.loads(x) for x in (r.G/'main_independent.jsonl').read_text().splitlines()];second=r.result(rows);assert first==second
r.checks()
p=json.loads((r.G/'clean_rebuild/producer.json').read_text());old=json.loads((r.R/'COMPARISON.json').read_text());new=r.report(second,p);assert new==old['comparison']
b={r.key(x):x for x in p}; cells=collections.defaultdict(lambda:{'records':0,'independent_spans':0,'producer_spans':0,'different_records':0,'missing':0,'extra':0})
for x in second:
 y=b[r.key(x)];a={json.dumps(z,separators=(',',':')) for z in x['spans']};q={json.dumps(z,separators=(',',':')) for z in y['spans']};g=cells[(x['language'],x['arm'],'null' if x['control'] else 'original')];g['records']+=1;g['independent_spans']+=len(a);g['producer_spans']+=len(q);g['different_records']+=a!=q;g['missing']+=len(q-a);g['extra']+=len(a-q)
assert {'/'.join(k):v for k,v in sorted(cells.items())}==old['by_cell']
assert r.nullcheck(rows,second)==old['null_invariants']
(r.G/'clean_rebuild/repeated_detector.json').write_text(json.dumps(second,sort_keys=True))
(r.R/'RECHECK.json').write_text(json.dumps({'records':len(second),'spans':sum(len(x['spans']) for x in second),'detector_exact':True,'oracle_zero_discrepancies':True,'all_comparison_cells_rebuilt':True,'null_invariants_repeat':True,'seconds':time.monotonic()-t},indent=2)+'\n')
r.clock('recheck_checkpoint')

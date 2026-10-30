import instrument623 as I, json,collections,statistics,hashlib,datetime,pathlib
D=I.D;G=I.G
I.clock('delivery_audit_start')
rows=json.loads((G/'main/rows.json').read_text());qs=[json.loads(x) for x in (G/'main/packets.jsonl').read_text().splitlines()];by={(q['trial'],q['id']):q for q in qs};rby={(r['trial'],r['id']):r for r in rows};trials=sorted({q['trial'] for q in qs});assert len(trials)==128
books=collections.defaultdict(collections.Counter)
for t in trials:
 a,b=by[t,'K0'],by[t,'LF4_TC6'];assert a['source_hash']==b['source_hash'] and a['pt']==b['pt'] and a['language']==b['language'] and a['book']==b['book'];assert all(a['key'][k]==b['key'][k] for k in ('deck','read','S'));book=a['book']['id'] if isinstance(a['book'],dict) else a['book'];books[a['language']][str(book)]+=1
out={}
for lang in ('all','en','fi'):
 ts=[t for t in trials if lang=='all' or by[t,'K0']['language']==lang]; z={}
 for arm in ('K0','LF4_TC6'):
  rs=[rby[t,arm] for t in ts];d={}
  for th in (23,25,27):
   dec=[I.decide(r,th) for r in rs];d[str(th)]={'other_floor_denominator':sum(x['other'] for x in dec),'other_and_triangle':sum(x['other'] and x['floors']['triangle'] for x in dec),'floors':{k:sum(x['floors'][k] for x in dec) for k in ('P','extras','closure','NC','triangle','offset')}}
  e8=[sum(r['lag'][:8])/r['S2'] for r in rs if r['S2']];z[arm]={'thresholds':d,'S2_median':statistics.median(r['S2'] for r in rs),'E8_median':statistics.median(e8) if e8 else None,'E8_missing':len(rs)-len(e8),'lag1_4_numerator':sum(sum(r['lag'][:4]) for r in rs),'lag1_4_denominator':sum(sum(r['opportunities'][:4]) for r in rs),'lag5_8_numerator':sum(sum(r['lag'][4:8]) for r in rs),'lag5_8_denominator':sum(sum(r['opportunities'][4:8]) for r in rs)}
 z['paired_floors']={}
 for th in (23,25,27):
  z['paired_floors'][str(th)]={}
  for f in ('P','extras','closure','NC','triangle','offset'):
   pairs=[(I.decide(rby[t,'LF4_TC6'],th)['floors'][f],I.decide(rby[t,'K0'],th)['floors'][f]) for t in ts];z['paired_floors'][str(th)][f]=I.binary_aggregate(pairs)['paired']
 out[lang]=z
I.save(D/'SUPPLEMENT.json',{'groups':out,'book_quotas':books,'paired_source_and_core_verified':len(trials),'all_chars_physically_replayed':json.load(open(D/'MAIN_VALIDATION.json'))['chars']})
# Rebuild final reporter from serialized rows into empty owned storage.
rdir=G/'report_rebuild';rdir.mkdir();rebuilt=I.aggregate(json.loads((G/'main/rows.json').read_text()));I.save(rdir/'tables.json',rebuilt);(rdir/'table.md').write_text(I.render(rebuilt));assert json.loads((rdir/'tables.json').read_text())==json.loads((D/'MAIN_TABLES.json').read_text()) and (rdir/'table.md').read_text()==(D/'MAIN_TABLE.md').read_text()
I.save(D/'REPORT_REBUILD.json',{'status':'PASS','json':'parsed exact','markdown':'byte exact','paired_source_and_core_groups':len(trials),'book_quotas':books})
I.clock('delivery_audit_complete')

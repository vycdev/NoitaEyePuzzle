"""Post-run explicit cross-field audit of every retained full-size fixture."""
import pathlib,json,datetime
import measure_733 as M
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';files=sorted(G.glob('fixture_*/rows.json'));result=[]
for f in files:
 rows=json.loads(f.read_text())
 for r in rows:
  h,o=r['lag_hits'],r['lag_opportunities'];assert len(h)==len(o)==64 and all(isinstance(a,int) and isinstance(b,int) and 0<=a<=b<=36 for a,b in zip(h,o));assert r['S2']==sum(h[:32]) and r['E8']==(sum(h[:8])/r['S2'] if r['S2'] else None)
  assert 0<=r['extras']<=r['passages'] and 0<=r['triangle_agreements']<=83 and r['triangle_failures']>=0 and r['noncommuting']>=0 and r['doubles']>=0 and r['closures']>=0 and r['closure_status'] in ('AT_LEAST','EXACT','UNKNOWN')
  assert (r['J5'],r['C5'])==M.flags(r,h,o,r['doubles'])
 result.append({'fixture':f.parent.name,'rows':len(rows)})
(D/'FIXTURE_COHERENCE_733.json').write_text(json.dumps({'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'chronology':'Post-main explicit graph-summary range and cross-field audit; per-row lag bounds, S2/E8 and flags were already checked by both consumers before pilot. This additional audit is not a pre-pilot check and does not construct physical graph realizations for fixtures.','fixtures':result},indent=2)+'\n');print('coherence',len(result),'fixtures',sum(r['rows'] for r in result))

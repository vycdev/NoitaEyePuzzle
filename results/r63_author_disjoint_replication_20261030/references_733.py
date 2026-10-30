"""Recount authenticated 644 and 707 compact sufficient rows; no factory reducer imports."""
import os
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
import pathlib,json,hashlib,time,datetime
import consumer_733 as C,rebuild_733 as R
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030');FRESH=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/r63_fresh_book_replication_20261030');root=D.parents[1]
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while x:=f.read(1048576):h.update(x)
 return h.hexdigest()
def ident(rows):return {f"{r['trial']}:{r['id']}":{k:r[k] for k in ('source_hash','deck_hash','core_hash','key_hash')} for r in rows}
def convert(x):
 t=x['trial'];a=x['id'];return {'trial':t,'id':a,'book':x['book']['id'],'language':x['language'],'source_hash':f'archival:{t}','deck_hash':f'archival:{t}','core_hash':f'archival:{t}','key_hash':f'archival:{t}:{a}','J5':x['joint'],'C5':x['group_corner'],'S2':x['S2'],'E8':x['E8'],'lag_hits':x['lag_counts'],'lag_opportunities':x['opportunities'],'doubles':x['doubles'],**{k:x[k] for k in ('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets')}}
def main():
 start=time.monotonic();pins=[];oldpins=json.loads((root/'results/r63_fresh_book_replication_20261030/REFERENCE_AUTHENTICATION.json').read_text())['pins']
 for x in oldpins:
  p=pathlib.Path(x['path']);assert p.stat().st_size==x['bytes'] and digest(p)==x['sha256'];pins.append(x)
 mf=json.loads((FRESH/'GENERATED_MANIFEST.json').read_text()); wanted={'generated/main/rows.jsonl','generated/main/jobs.json'}
 for x in mf['files']:
  if x['path'] in wanted:
   p=FRESH/x['path'];assert p.stat().st_size==x['bytes'] and digest(p)==x['sha256'];pins.append({'path':str(p),'bytes':x['bytes'],'sha256':x['sha256']});wanted.remove(x['path'])
 assert not wanted
 rows=[];jobs={}
 with (OLD/'generated/main/rows.jsonl').open() as f:
  for line in f:
   x=json.loads(line)
   if x['id'] in ('R_6_3','K0'):
    r=convert(x);rows.append(r);jobs[r['trial']]={'trial':r['trial'],'book':r['book'],'language':r['language']}
 assert len(rows)==8192 and len(jobs)==4096
 newer=[json.loads(line) for line in (FRESH/'generated/main/rows.jsonl').open()];nplan=json.loads((FRESH/'generated/main/jobs.json').read_text());assert len(newer)==2048 and len(nplan)==1024
 receipts={}
 for name,rr,plan,seed,expected in [('644',rows,list(jobs.values()),73320261033,(758,128,.153803)),('707',newer,nplan,73320261034,(181,39,.138657))]:
  ids=ident(rr);tab,arr=C.report(rr,plan,seed,ids,2000)
  # independent consumer receives separately materialized identifiers
  other,arr2=R.rebuild(rr,plan,seed,ids,2000);assert tab==other and arr==arr2 and C.markdown(tab)==R.render(other)
  a=tab['full']['arms'];assert (a['R_6_3']['C5'],a['K0']['C5'])==expected[:2] and abs(tab['full']['equal_language_book_difference']-expected[2])<.00000051
  p=G/('reference_'+name);p.mkdir();(p/'rows.json').write_text(json.dumps(rr,separators=(',',':')));(p/'plan.json').write_text(json.dumps(plan,separators=(',',':')));(p/'identities.json').write_text(json.dumps(ids,separators=(',',':')));(p/'tables.json').write_text(json.dumps(tab,sort_keys=True,indent=2)+'\n');(p/'draws.json').write_text(json.dumps(arr,separators=(',',':')));(p/'tables.md').write_text(C.markdown(tab));receipts[name]={'pairs':tab['full']['n'],'C5':[a['R_6_3']['C5'],a['K0']['C5']],'standardized':tab['full']['equal_language_book_difference'],'seed':seed,'independent_rebuild':True}
 (D/'REFERENCE_733.json').write_text(json.dumps({'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pins':pins,'cohorts':receipts,'seconds':time.monotonic()-start,'identity_qualification':'644 archived summaries have explicit paired placeholders, not physical key hashes; 16 original packets independently verified in OLD_CONTROLS.'},indent=2)+'\n');print('reference PASS',receipts,flush=True)
if __name__=='__main__':main()

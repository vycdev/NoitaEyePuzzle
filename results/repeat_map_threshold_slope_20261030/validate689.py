import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,pathlib,time,datetime,hashlib
import analysis689 as a, rebuild689 as b, audit689 as audit, pilot689 as pilot
from pilot_supplement689 import sig
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'; src=pilot.src

def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 pilot.clock('validation_before');t=time.monotonic();seal=json.load(open(D/'CENSUS_SEAL.json'));assert seal['status']=='SEALED'
 rows=[];differences=[]
 with open(G/'compact_rows.jsonl') as own,open(src/'rows.jsonl') as saved:
  for ol,sl in zip(own,saved):
   r=json.loads(ol);s=json.loads(sl);assert (r['trial'],r['id'])==(s['trial'],s['id']);rows.append(r)
   for field,actual in [('R',r['R']),('J',r['J']),('M',r['M']),('group_corner',r['C']),('point',r['Q']['100']),('E',r['E']['100'])]:
    if s[field]!=actual:differences.append({'trial':r['trial'],'id':r['id'],'field':field,'saved':s[field],'own':actual})
   assert r['R']==r['J']+r['M']
   # Independently reconstruct each Q/E from sealed numeric coordinates.
   for p in (100,95,90,80,70):
    q=all(r[k]>=(p*v+99)//100 for k,v in zip(('R','J','M'),(363,111,252)))
    assert r['Q'][str(p)]==q and r['E'][str(p)]==(r['C'] and q)
  assert not own.readline() and not saved.readline()
 save(D/'ARCHIVE_COMPARISON.json',{'status':'PASS' if not differences else 'DISCREPANCY','rows':len(rows),'discrepancies':differences,'fields':['R','J','M','group_corner','point','E'],'scope':'post-seal comparison; raw floor/lag reconstruction only on independently audited sample'})
 if differences:return
 assert len(rows)==45056;pilot.clock('archive_comparison_checkpoint')
 # Complete two independent event and table consumers; exact JSON with declared rounding.
 report=a.summarize(rows);m1=a.markdown(report);other=b.tables(rows);m2=b.render(other)
 assert sig(report)==sig(other) and m1==m2
 d=G/'final_report';d.mkdir(exist_ok=False)
 save(d/'tables.json',sig(report));save(d/'rebuild.json',sig(other));(d/'tables.md').write_text(m1);(d/'rebuild.md').write_text(m2)
 (D/'TABLES.md').write_text(m1)
 compact=sig(report)
 for vals in compact['summary'].values():
  for v in vals.values():v['new_E_count']=len(v.pop('new_E_ids'))
 save(D/'SUMMARY.json',compact);pilot.clock('independent_final_tables_checkpoint')
 # Preselected first 16 complete blocks; 8 per language, all nine books.
 ids=json.load(open(D/'PILOT.json'))['trials'][:16];packets=[];raw=[]
 with open(src/'packets.jsonl') as pf,open(src/'rows.jsonl') as rf:
  for pl,rl in zip(pf,rf):
   p=json.loads(pl);r=json.loads(rl)
   if p['trial'] not in ids:break
   packets.append(p);raw.append(r)
 assert len(packets)==80 and len({p['book']['id'] for p in packets})==9 and sum(p['language']=='en' for p in packets)==40
 by={(r['trial'],r['id']):r for r in rows}; audits=[]; auditpath=G/'audit_progress.jsonl'
 with auditpath.open('x') as out:
  for p,r in zip(packets,raw):
   q=audit.audit(p,r);own=a.event_row(p,r);assert own==by[p['trial'],p['id']];audits.append(q);out.write(json.dumps(q)+'\n');out.flush()
   if len(audits)%10==0:pilot.clock('independent_physical_discovery_'+str(len(audits)))
 jobs=json.load(open(src/'jobs.json'));replay_ids=set(ids[:8]);seconds,n=pilot.replay(replay_ids,jobs,packets,'validation_replay');assert n==40
 regenerated=[json.loads(x) for x in open(G/'factory/validation_replay/packets.jsonl')];saveraw={(r['trial'],r['id']):r for r in raw}
 for p in regenerated:assert a.event_row(p,saveraw[p['trial'],p['id']])==by[p['trial'],p['id']]
 v={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'all_rows':len(rows),'archive_discrepancies':len(differences),'own_uf_bfs_all_rows':True,'independent_complete_table_json_and_markdown_match':True,'canonical_significant_digits':10,'markdown_precision':'8 significant digits for intervals and p; 8 decimal places for rates','slow_distinct_trials':ids,'slow_packets':audits,'slow_languages':{'en':8,'fi':8},'slow_books':sorted({p['book']['id'] for p in packets}),'physical_characters':80*1027,'seed_trials':ids[:8],'regenerated_objects':n,'seed_seconds':seconds,'regenerated_packets_and_own_rows_identical':True,'elapsed_seconds':time.monotonic()-t}
 save(D/'VALIDATION.json',v);pilot.clock('validation_checkpoint');print(json.dumps({'status':'PASS','audits':len(audits),'regenerated':n,'seconds':v['elapsed_seconds']}),flush=True)
if __name__=='__main__':main()

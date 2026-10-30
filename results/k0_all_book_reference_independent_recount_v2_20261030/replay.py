"""Frozen full replay, independent historical-schema comparison and exact rebuild."""
import json,sys,time
from pathlib import Path
import recount as r, historical as h
P=Path(__file__).resolve().parent

def main(dest):
 dest.mkdir(parents=True,exist_ok=False);t=time.monotonic();assert r.sha(r.RAW)==r.HASH
 jobs=json.loads((r.PROD/'JOBS.json').read_text());rows=[];chars=0
 for i,line in enumerate(r.RAW.open()):
  z=json.loads(line);assert (z['trial'],z['cohort'])==(jobs[i]['trial'],jobs[i]['cohort']);chars+=r.physical(z);hh,oo=r.lag_a(z['S']);assert (hh,oo)==r.lag_b(z['S']);s,e=r.values(hh)
  rows.append({k:z[k] for k in ('trial','cohort','book','language')}|{'hits':hh,'opportunities':oo,'S2':s,'E8':e})
 r.identity(rows);r.save(dest/'rows.json',rows);x=r.aggregate(rows);r.save(dest/'result.json',x);(dest/'numerical.txt').write_text(r.render(x));r.save(dest/'seal.json',{'raw_sha256':r.HASH,'rows_sha256':r.sha(dest/'rows.json'),'result_sha256':r.sha(dest/'result.json'),'prose_sha256':r.sha(dest/'numerical.txt'),'groups':len(rows),'characters':chars,'seconds':time.monotonic()-t});print('sealed',len(rows),chars,time.monotonic()-t,flush=True)

def comparison(dest):
 assert r.sha(dest/'result.json')==json.loads((dest/'seal.json').read_text())['result_sha256']
 rows=json.loads((dest/'rows.json').read_text());x=json.loads((dest/'result.json').read_text());view=h.historical_view(x)
 summary=json.loads((r.PROD/'SUMMARY.json').read_text());supp=json.loads((r.PROD/'SUPPLEMENT.json').read_text());scores=[json.loads(l) for l in (r.PROD/'generated/main/scores.jsonl').open()]
 errors=h.compare(view,summary,supp,scores,rows)+h.shared_floors(scores,summary,supp)
 boot=supp['bootstrap'];checks={'draws':boot['draws']==4000,'producer_seed':boot['seed']==515009000,'own_seed':r.SEED==540009000,'all_undefined_zero':all(v==0 for ds in x['bootstrap_undefined'].values() for v in ds.values())}
 for k,v in checks.items():
  if not v:errors.append({'path':'bootstrap/'+k,'own':v,'producer':True})
 r.save(dest/'comparison.json',{'errors':errors,'bootstrap_checks':checks,'own_seed':r.SEED,'producer_seed':boot['seed'],'note':'different random schedules; endpoints are Monte Carlo differences'})
 print('comparison discrepancies',len(errors),flush=True)
if __name__=='__main__':
 d=Path(sys.argv[2]); {'replay':main,'compare':comparison}[sys.argv[1]](d)

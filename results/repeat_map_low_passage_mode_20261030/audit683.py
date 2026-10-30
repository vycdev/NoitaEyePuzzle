import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,sys,json,time,collections,subprocess,datetime
from graph683 import recount
from scan683 import clock,rows,S,G,D
sys.path.insert(0,str(G/'reused611'))
import audit611 as A
from second599 import verify
clock('audit_prepare_before');start=time.monotonic();jobs=json.loads((S/'jobs.json').read_text()); saved={(r['trial'],r['id']):r for r in rows(S/'rows.jsonl')};ids=[];books=set();langs=collections.Counter()
for q in jobs:
 if q['id']!='K0':continue
 r=saved[q['trial'],'K0'];lang=r['language'];book=r['book']['id']
 if len(ids)<16 and langs[lang]<8 and ((lang,book) not in books or len(books)==9):ids.append(q['trial']);books.add((lang,book));langs[lang]+=1
assert len(ids)==16 and len(books)==9 and langs=={'en':8,'fi':8}
replay=[];rl=collections.Counter()
for t in ids:
 lang=saved[t,'K0']['language']
 if rl[lang]<4:replay.append(t);rl[lang]+=1
assert len(replay)==8
packets=[];n=sum(q['trial'] in ids for q in jobs)
for p in rows(S/'packets.jsonl'):
 if p['trial'] in ids:packets.append(p)
 if len(packets)==n:break
assert len(packets)==80
clock('audit_prepare_checkpoint');clock('physical_before');t=time.monotonic();chars=sum(verify(p) for p in packets);physical=time.monotonic()-t;clock('physical_checkpoint')
clock('slow_before');t=time.monotonic()
for p in packets:
 H=A.slow_detect(p['S']);assert H==p['H'];v=recount(H);r=saved[p['trial'],p['id']];assert v==(r['passages'],r['R'],r['J'],r['M'])
slow=time.monotonic()-t;clock('slow_checkpoint')
clock('regeneration_before');t=time.monotonic();g=G/'seed_replay';g.mkdir(exist_ok=True);dest=g/'packets.jsonl';dest.unlink(missing_ok=True);(g/'jobs.json').write_text(json.dumps([q for q in jobs if q['trial'] in replay]));e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='661000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));(G/'tmp').mkdir(exist_ok=True);(G/'cache').mkdir(exist_ok=True)
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'worker661.cjs'),str(g/'jobs.json'),str(dest),str(datetime.datetime.fromisoformat('2026-10-30T11:33:29+00:00').timestamp()+9600)],env=e,check=True)
regenerated=list(rows(dest));want=[p for p in packets if p['trial'] in replay];assert regenerated==want and len(regenerated)==40
for p in regenerated:
 r=saved[p['trial'],p['id']];assert recount(p['H'])==(r['passages'],r['R'],r['J'],r['M'])
regen=time.monotonic()-t;clock('regeneration_checkpoint')
result={'status':'PASS','distinct_trials':ids,'book_by_trial':{str(t):saved[t,'K0']['book'] for t in ids},'language_counts':dict(langs),'distinct_books':len(books),'arms':sorted(set(p['id'] for p in packets)),'packets':len(packets),'characters':chars,'physical_seconds':physical,'slow_detector_seconds':slow,'regenerated_trials':replay,'regenerated_packets':len(regenerated),'regeneration_seconds':regen,'complete_packet_identity':True,'independent_measures_match':True,'total_seconds':time.monotonic()-start}
(D/'AUDIT.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')

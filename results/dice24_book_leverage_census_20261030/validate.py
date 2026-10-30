import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import census as c
import collections,json,random,math
from fractions import Fraction
c.clock('before_validation');q,by,prior,jobs=c.auth();rr=json.loads((c.G/'rows.json').read_text());t=json.loads((c.P/'TABLES.json').read_text());proto=json.loads((c.R/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books'];seen=set()
for x in q:
 b=proto[x['trial']%9];assert (x['book']['id'],x['book']['language'])==(b['book'],b['language']);seen.add(b['book'])
assert len(seen)==9
# Independent route: integer signed sums and exact rational weights, directly from keyed carrier records.
g={}
for r in rr:
 k=(r['trial'],r['id']);assert k not in g;g[k]=r
assert len(g)==512
for a,b in [('DICE24','DICE24_NULL'),('K0','K0_NULL'),('DICE24','K0')]:
 name=a+'-'+b;v=t[name];trials=sorted({k[0] for k in g});books=sorted({str(r['book']['id']) for r in rr})
 for deleted in [None]+books:
  selected=[i for i in trials if str(g[i,a]['book']['id'])!=deleted];groups=collections.defaultdict(list)
  for i in selected:
   x,y=g[i,a],g[i,b];assert x['book']==y['book'] and x['language']==y['language'];groups[(x['language'],str(x['book']['id']))].append(int(x['C5'])-int(y['C5']))
  mix=Fraction(sum(map(sum,groups.values())),len(selected));langs={l:[Fraction(sum(vv),len(vv)) for (lang,_),vv in groups.items() if lang==l] for l in ('en','fi')};eq=sum((sum(langs[l],Fraction())/len(langs[l]) for l in langs),Fraction())/2
  stored=v['full'] if deleted is None else v['deletions'][deleted];assert math.isclose(float(mix),stored['mixture'],abs_tol=1e-15) and math.isclose(float(eq),stored['equal_book_language_half'],abs_tol=1e-15)
  for (_,book),vv in groups.items():assert stored['books'][book]['n']==len(vv) and stored['books'][book]['net']==sum(vv)
# Fresh regeneration, canonical packet comparison, independently rediscover and physically replay.
rp=c.lines(c.G/'replay.jsonl');assert len(rp)==32 and all(x==by[x['trial'],x['id']] for x in rp);c.discovercheck(rp,'replay');rec,chars=c.runrows(rp,by,prior);lookup={(r['trial'],r['id']):r for r in rr};assert all(x==lookup[x['trial'],x['id']] for x in rec)
for x in rp:assert c.second_lag(x['S'])==(lookup[x['trial'],x['id']]['counts'],lookup[x['trial'],x['id']]['opportunities'])
c.clock('replay_checkpoint')
# Rebuild all numerical tables and generated Markdown from the serialized rows in empty storage.
out=c.G/'rebuild';out.mkdir(exist_ok=False);bt=c.tables(c.blocks(json.loads((c.G/'rows.json').read_text())));c.save(out/'tables.json',bt);c.write_report(bt,out/'report.md');assert bt==t and (out/'report.md').read_bytes()==(c.G/'report.md').read_bytes()
# Additional book-stratified, language-only paired bootstrap for primary and secondaries.
intervals={}
for a,b in [('DICE24','DICE24_NULL'),('K0','K0_NULL'),('DICE24','K0')]:
 intervals[a+'-'+b]={}
 for lang in ('en','fi'):
  gr=collections.defaultdict(list)
  for z in c.blocks(rr):
   if z['language']==lang:gr[z['book']].append(z['arms'][a]-z['arms'][b])
  rng=random.Random(636030);v=[]
  for _ in range(5000):v.append(sum(rng.choice(xs) for xs in gr.values() for __ in xs)/sum(map(len,gr.values())))
  v.sort();intervals[a+'-'+b][lang]=[v[124],v[4874]]
c.save(c.P/'VALIDATION.json',{'status':'PASS','identity_source_rule':'trial modulo 9 against pinned protocol source book list and packet metadata','independent_identity_weight_deletion':'512 carrier identities, 3 comparisons, full and each of 9 deletions; exact rational route','second_raw_lag':'all 512 carriers','independent_discovery':'all main saved passage sets against pinned 616 independent discovery; regenerated 32 sets freshly rediscovered','replayed_blocks':8,'replayed_carriers':32,'physical_characters':chars,'packet_and_recount_equal':True,'serialized_rebuild_tables_and_markdown':True,'language_pointwise_bootstrap_intervals':intervals,'null':'2048 feasibility-conditioned proposals, 100000 attempt cap per body; no uniformity or mixing claim','generator_copy':'generated/producer copy of step 616; path-root adjustments and one explicit input path allowlist only'})
c.clock('validation_checkpoint')

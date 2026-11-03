"""Second-tier release: exact owned950/951 searches, one pass per passing cell."""
from dnam961_t2 import *
TAG=sys.argv[2]
assert TAG in ["H3O1","OWNER"]
SOURCE_RESULT="T2_RESUMED_H3_RESULTS.json"if TAG=="H3O1"else"T2_OWNER_RULE_RESULTS.json"
from dnam961_eye import EYE,EYE_SHA

def freeze():
 clock('stage5_eye_freeze_before');cfg=read(R/'SECOND_TIER.json');res=read(R/SOURCE_RESULT);assert all(c['cell']not in {r['cell']for r in read(R/'T2_EYE_RESULTS.json')['results']}for c in res['cells']if c['label']=='GATE_PASSES')
 cells=[]
 for j,c in enumerate(x for x in res['cells']if x['label']=='GATE_PASSES'):
  cells.append({**{k:v for k,v in c.items()if k in ['cell','rule','variant','family','backend','case_cap_seconds']},'null_seeds':[961954000+(100 if TAG=="OWNER"else 0)+4*j+i for i in range(4)]})
 files={str(p.relative_to(ROOT)):sha(p)for p in(ROOT/'scripts').glob('dnam961_t2*')if p.is_file()};files.update({f'scripts/dnam961_{n}':sha(ROOT/f'scripts/dnam961_{n}')for n in ['common.py','parents.py','sources.py','fresh_sources.py','t2_sources.py']});files.update({str((R/n).relative_to(ROOT)):sha(R/n)for n in ['SECOND_TIER.json','T2_RESULTS.json',SOURCE_RESULT,'T2_BUILD.json','SOURCES_T2.json']})
 doc=dict(cells=cells,scientific_files=files,cache_path=str(EYE),cache_sha256=EYE_SHA,framing='Exact copied950variant segments/offsets;951CTbase933. Input arrays remain authenticated933nine reset-body arrays, grouped only by frozen950model.',ranking='SECOND_TIER.json',stop='Any legal Eye key stops all later Eye runs regardless of946v3 acceptance; save key/naming/advance, full text, release commit and exact output hash',nulls='Four Eye-parent nulls, certified before any search; all four must be exhaustive and0legal keys before the parent; identical gate cap/model',depth='950observed joint-search segment-prefix maxima projected to original bodies;951observed bodyprefixmaxima. Lower bounds under cross-body pruning, report only.',machine_cap_seconds=12000,created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());write(R/f'EYE_FREEZE961_T2_{TAG}.json',doc)
 (R/f'EYE_RUN961_T2_{TAG}.md').write_text('# EYE_RUN961_T2\n\nThis protocol, EYE_FREEZE961_T2_MORE.json and all pinned files must be committed AND pushed before accessing the authenticated933cache for the second tier. Only fresh961gates listed asGATE_PASSES are released. '+doc['nulls']+'. '+doc['stop']+'. Original950framing/951CTnaming and946v3selection stay frozen; no extra key parameter or alternative framing is added. Capped searches remain UNKNOWN. Two numerical workers for independent null searches while slotidle; one sequential parent pass prevents starts after a candidate. All18explicit queue cells have already been gated,deferred or labeled.\n')
 clock('stage5_eye_freeze_checkpoint',passes=len(cells))
def release(cfg):
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 for rel,h in cfg['scientific_files'].items():assert sha(ROOT/rel)==h,('T2_FROZEN_CHANGE',rel)
 for p in[R/f'EYE_RUN961_T2_{TAG}.md',R/f'EYE_FREEZE961_T2_{TAG}.json']+[ROOT/p for p in cfg['scientific_files']]:assert subprocess.check_output(['git','show',commit+':'+str(p.relative_to(ROOT))])==p.read_bytes()
 subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True);return commit

def run():
 cfg=read(R/f'EYE_FREEZE961_T2_{TAG}.json');commit=release(cfg);workers=clock('stage5_eye_before');results=[]
 if not cfg['cells']:
  write(R/f'T2_{TAG}_EYE_RESULTS.json',dict(results=[],eye_cache_read=False,release_commit=commit));clock('stage5_eye_checkpoint',runs=0);return
 assert not(R/f'T2_{TAG}_EYE_READ_STARTED.json').exists(),'ONE_T2_CACHE_READ'
 write(R/f'T2_{TAG}_EYE_READ_STARTED.json',dict(release_commit=commit,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 raw=EYE.read_bytes();assert hashlib.sha256(raw).hexdigest()==EYE_SHA;parent=json.loads(raw)['ciphertext'];assert list(map(len,parent))==L
 write(G/'t2/eye/PARENT933.json',dict(ciphertext=parent))
 for c in cfg['cells']:
  workers=clock('stage5_eye_cell_'+c['cell']);start=time.monotonic();nulls=[];certs=[]
  for i,seed in enumerate(c['null_seeds']):
   ct,cert=structural(parent,seed,{});nulls.append(ct);certs.append(cert);write(G/f't2/eye_more/inputs/{c["cell"]}_NULL{i}.json',dict(ciphertext=ct,certificate=cert))
  write(R/f'T2_{TAG}_EYE_CERTS_{c["cell"]}.json',dict(rows=certs,all_before_search=True))
  with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn'))as pool:seals=list(pool.map(work,[(c,'eye_more','NULL',i,c['case_cap_seconds'])for i in range(4)]))
  charge('stage5_eye_nulls_'+c['cell'],time.monotonic()-start,workers);audit_start=time.monotonic()
  for sr,ct in zip(seals,nulls):
   out=read(R/sr['output'])
   for h in out['hits']:certify(c,ct,h)
   sr['keys']=len(out['hits']);sr['capped']=out['capped']
  charge('stage5_eye_null_replay_'+c['cell'],time.monotonic()-audit_start);write(R/f'T2_{TAG}_EYE_NULL_SEAL_{c["cell"]}.json',dict(outputs=seals,before_parent_search=True))
  if any(sr['keys']or sr['capped']for sr in seals):r=dict(cell=c['cell'],label='NULL_ACCEPTS'if any(sr['keys']for sr in seals)else'INCOMPLETE',eye_run=False,outputs=seals)
  else:
   start=time.monotonic();write(G/f't2/eye_more/inputs/{c["cell"]}_EYE0.json',dict(ciphertext=parent));sr=work((c,'eye_more','EYE',0,c['case_cap_seconds']));out=read(R/sr['output']);hits=out['hits']
   for h in hits:certify(c,parent,h)
   depths=out.get('body_depths')
   charge('stage5_eye_parent_'+c['cell'],time.monotonic()-start);sr['keys']=len(hits);sr['capped']=out['capped'];label='EYE_CANDIDATE'if hits else'INCOMPLETE'if out['capped']else'EYE_EMPTY';r=dict(cell=c['cell'],label=label,eye_run=True,legal_keys=len(hits),outputs=seals+[sr],body_depths=depths)
   if hits:
    candidates=[dict(key=h.get('key',h.get('word')),advance=h.get('advance'),parameter=h.get('parameter'),map=h.get('map'),texts=[''.join(ABC[27][x]for x in b)for b in h['plaintext']])for h in hits[:4]];write(R/'T2_EYE_CANDIDATE.json',dict(cell=c['cell'],release_commit=commit,output_sha256=sr['output_sha256'],candidates=candidates));print('EYE_CANDIDATE '+c['cell'],flush=True)
  results.append(r);write(R/f'T2_{TAG}_EYE_RESULTS.json',dict(results=results,eye_cache_read=True,release_commit=commit,stopped_on_candidate=r['label']=='EYE_CANDIDATE'));clock('stage5_eye_cell_checkpoint_'+c['cell'],label=r['label'])
  if r['label']=='EYE_CANDIDATE':break
 clock('stage5_eye_checkpoint',counts=dict(collections.Counter(r['label']for r in results)))
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()

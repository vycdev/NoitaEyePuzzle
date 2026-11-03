"""Pushed-release guarded, single Eye pass per cell; input-only workers."""
from dnam961_native import *
from dnam961_groups import legal_count,verify_groups
from dnam961_parents import structural
from dnam961_continue_gates import scientific
from dnam961_fresh_sources import ABC
import concurrent.futures,multiprocessing
EYE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/joint_labelprop_20261102/M62D/generated/EYE_INPUT.json')
EYE_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def freeze():
 clock('stage4_freeze_before');gates=read(R/'GATE_RESULTS.json');assert len(gates['cells'])==84
 previous=read(R/'EYE_RESULTS.json').get('results',[])if(R/'EYE_RESULTS.json').exists()else[];done={r['cell']for r in previous};batch=len(list(R.glob('EYE_FREEZE961_BATCH*.json')));snapshot=f'EYE_BATCH{batch}_GATE_RESULTS.json';write(R/snapshot,gates)
 passed=[x for x in gates['cells']if x['label']=='GATE_PASSES'and x['cell']not in done];cells=[]
 for c in passed:
  j=next(i for i,z in enumerate(read(R/'CELLS.json')['cells'])if z['cell']==c['cell']);cells.append({**{k:c[k]for k in ['cell','rule','layout','A','case_cap_seconds']},'null_seeds':[961900000+4*j+i for i in range(4)]})
 files=scientific();files.update({f'scripts/dnam961_eye_r2.py':sha(Path(__file__))});files.update({str((R/n).relative_to(ROOT)):sha(R/n)for n in ['CELLS.json','OVERLAP.json','ENGINE_EQUIVALENCE.json','PILOTS.json',snapshot,'BUILD.json','SOURCES.json','SOURCES_R2.json','SOURCE_FRESHNESS_ADDITIONAL_AUDIT.json','SOURCE_REUSE_IMPACT.json']})
 files['scripts/dnam961_moregates.py']=sha(ROOT/'scripts/dnam961_moregates.py')
 cfg=dict(fresh_source_repair='R2gates use1550in placeof1540. Eight already-executed A27cells remain uncredited and are never rerun.',batch=batch,cells=cells,scientific_files=files,cache_path=str(EYE),cache_sha256=EYE_SHA,framing='Authenticated933 cache ciphertext as-is; independent nine resets, lowercase declared A30/A27, no supplied symbol, all words/m/o/q, exact native legality',fresh_nulls='Four certified Eye-parent nulls per cell from pinned942/904/759 builder; same frozen search/cap; all four outputs must be exhaustive and key-empty before the one parent pass',prediction='Does any bounded word-correlated initial naming admit a complete legal shared key? Historical all-nine lengths/openings/no-double/isomorph metadata used; no held-out statistical claim.',stop='Any legal Eye key => EYE_CANDIDATE, immediately stop subsequent Eye cells; record exact full key/text/output/release commit, even if unreadable',depth_scope='Observed legal body-prefix depths at executed joint search nodes; lower bounds on individual full-domain maxima; warmup-only rejection yields zero later trace, not an individual-depth exclusion',machine_cap_seconds=12000,seed_range=[961000000,961999999],created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/'EYE_FREEZE961.json',cfg)
 (R/'EYE_RUN961.md').write_text('# EYE_RUN961 — frozen release\n\nCommit and push this protocol, EYE_FREEZE961.json and all pinned scientific files before parsing the authenticated933 cache. '+cfg['fresh_nulls']+'. '+cfg['stop']+'. Per-cell settings, seeds and source hashes are in EYE_FREEZE961.json. Every gate has four fresh natural plants and four independently certified synthetic-parent nulls, all outputs sealed before grading. Exact action/deck grouping compresses duplicate outputs only. Every key in every group has the same proven physical effect, and each group independently decrypts/re-encrypts all nine bodies. The first actual-input candidate is recorded regardless of language appearance. Caps are unresolved, never empty. The search has no language-guided tuning.\n\nDepth reports: '+cfg['depth_scope']+'. Two numerical workers while slot is idle, one while it runs; serial Eye cells prevent post-candidate starts; parallel nulls share only input ciphertext. No additional Eye runner or framing is authorized.\n')
 (R/f'EYE_RUN961_BATCH{batch}.md').write_bytes((R/'EYE_RUN961.md').read_bytes());write(R/f'EYE_FREEZE961_BATCH{batch}.json',cfg)
 clock('stage4_freeze_checkpoint',passing_cells=len(cells))
def release(cfg):
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 for rel,h in cfg['scientific_files'].items():assert sha(ROOT/rel)==h,('FROZEN_SOURCE_CHANGED',rel)
 for p in[R/'EYE_RUN961.md',R/'EYE_FREEZE961.json']+[ROOT/p for p in cfg['scientific_files']]:
  rel=str(p.relative_to(ROOT));assert subprocess.check_output(['git','show',commit+':'+rel])==p.read_bytes(),('PROTOCOL_NOT_COMMITTED',rel)
 subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True);return commit

def search_worker(task):
 c,kind,i=task;name=c['cell']+f'_{kind}{i}';inp=read(G/f'eye/inputs/{name}.json');e=LayoutEngine(c['A'],grouped=True);out=e.search(inp['ciphertext'],c['rule'],c['layout'],cap=c['case_cap_seconds']);p=G/f'eye/outputs/{name}.json';write(p,out)
 return dict(kind=kind,index=i,input=str((G/f'eye/inputs/{name}.json').relative_to(R)),output=str(p.relative_to(R)),input_sha256=sha(G/f'eye/inputs/{name}.json'),output_sha256=sha(p),seconds=out['seconds'],keys=legal_count(out),capped=out['capped'],body_depths=out['body_depths'],production_calls=out['production_calls'])
def run():
 cfg=read(R/'EYE_FREEZE961.json');commit=release(cfg);workers=clock('stage4_before');results=read(R/'EYE_RESULTS.json').get('results',[])if(R/'EYE_RESULTS.json').exists()else[];prior_count=len(results);ph=Physical()
 if not cfg['cells']:
  write(R/'EYE_RESULTS.json',dict(results=results,eye_cache_parsed=bool(results),release_commit=commit,reason='No passing gate'));clock('stage4_checkpoint',eye_runs=0);return
 assert not(R/f'EYE_READ_STARTED_BATCH{cfg["batch"]}.json').exists(),'NO_SECOND_BATCH_EXECUTION'
 write(R/f'EYE_READ_STARTED_BATCH{cfg["batch"]}.json',dict(release_commit=commit,freeze_sha256=sha(R/'EYE_FREEZE961.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 if (G/'eye/AUTHENTICATED933.json').exists():
  parent=read(G/'eye/AUTHENTICATED933.json')['ciphertext'];assert digest(parent)==read(R/'EYE_INPUT_RECEIPT.json')['ciphertext_digest']
 else:
  raw=EYE.read_bytes();assert hashlib.sha256(raw).hexdigest()==EYE_SHA;parent=json.loads(raw)['ciphertext']
 assert list(map(len,parent))==L and all(type(x)is int and 0<=x<83 for b in parent for x in b)
 write(G/'eye/AUTHENTICATED933.json',dict(ciphertext=parent))
 if not(R/'EYE_INPUT_RECEIPT.json').exists():write(R/'EYE_INPUT_RECEIPT.json',dict(source_sha256=EYE_SHA,source_path=str(EYE),authenticated933_cache=True,release_commit=commit,lengths=L,ciphertext_digest=digest(parent)))
 for c in cfg['cells']:
  workers=clock('stage4_cell_'+c['cell']);start=time.monotonic();nulls=[];certs=[]
  for i,seed in enumerate(c['null_seeds']):
   ct,cert=structural(parent,seed,{});p=G/f'eye/inputs/{c["cell"]}_NULL{i}.json';write(p,dict(ciphertext=ct,certificate=cert));nulls.append(ct);certs.append(cert)
  write(R/f'EYE_NULL_CERTS961_{c["cell"]}.json',dict(rows=certs,all_four_certified_before_search=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
  with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn'))as pool:seals=list(pool.map(search_worker,[(c,'NULL',i)for i in range(4)]))
  charge('stage4_null_searches_'+c['cell'],time.monotonic()-start,workers);grade_start=time.monotonic()
  for sr,ct in zip(seals,nulls):verify_groups(read(R/sr['output']),c['A'],c['rule'],c['layout'],ct,ph)
  charge('stage4_null_cert_replay_'+c['cell'],time.monotonic()-grade_start)
  write(R/f'EYE_NULL_SEAL961_{c["cell"]}.json',dict(outputs=seals,all_four_outputs_sealed_before_parent=True))
  if any(s['keys']or s['capped']for s in seals):
   row=dict(cell=c['cell'],rule=c['rule'],layout=c['layout'],A=c['A'],label='NULL_ACCEPTS'if any(s['keys']for s in seals)else'INCOMPLETE',eye_run=False,outputs=seals);results.append(row)
  else:
   start=time.monotonic();write(G/f'eye/inputs/{c["cell"]}_EYE0.json',dict(ciphertext=parent));sr=search_worker((c,'EYE',0));out=read(R/sr['output']);cert=verify_groups(out,c['A'],c['rule'],c['layout'],parent,ph);charge('stage4_one_parent_'+c['cell'],time.monotonic()-start)
   label='EYE_CANDIDATE'if sr['keys']else'INCOMPLETE'if sr['capped']else'EYE_EMPTY';row=dict(cell=c['cell'],rule=c['rule'],layout=c['layout'],A=c['A'],label=label,eye_run=True,legal_keys=sr['keys'],outputs=seals+[sr],body_depths=sr['body_depths'],group_certificate=cert);results.append(row)
   if sr['keys']:
    candidates=[dict(key=h['key'],q=h['q'],group_size=len(h.get('group_keys',[h['key']])),texts=[''.join(ABC[c['A']][x]for x in b)for b in h['plaintext']])for h in out['hits'][:4]];write(R/'EYE_CANDIDATE.json',dict(cell=c['cell'],release_commit=commit,output_sha256=sr['output_sha256'],candidates=candidates));print('EYE_CANDIDATE '+c['cell'],flush=True)
  write(R/'EYE_RESULTS.json',dict(results=results,release_commit=commit,eye_cache_parsed=True,stopped_on_candidate=row['label']=='EYE_CANDIDATE',depth_scope=cfg['depth_scope']))
  write(R/f'EYE_RESULTS_BATCH{cfg["batch"]}.json',dict(results=results[prior_count:],release_commit=commit,freeze_sha256=sha(R/f'EYE_FREEZE961_BATCH{cfg["batch"]}.json')))
  clock('stage4_cell_checkpoint_'+c['cell'],label=row['label'])
  if row['label']=='EYE_CANDIDATE':break
 clock('stage4_checkpoint',counts=dict(collections.Counter(x['label']for x in results)))
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()

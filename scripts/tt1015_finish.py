"""Preserve full receipts, package the unsubmitted continuation and close ledgers."""
from tt1015_common import *
import shutil

def prepare():
 clock('stage6_prepare_before');rows=[json.loads(x)for x in(G/'eye_rows.jsonl').read_text().splitlines()]
 account=read(R/'CENSUS_MACHINE_ACCOUNT1015.json')
 if 'menu_seconds'not in account:
  cc=[json.loads(x)for x in(R/'CLOCK1015.jsonl').read_text().splitlines()];mb=next(x['awake_seconds']for x in cc if x['stage']=='stage3_menu_before');me=next(x['awake_seconds']for x in cc if x['stage']=='stage3_menu_checkpoint');account['menu_seconds']=me-mb;account['total_machine_seconds']+=me-mb;assert account['total_machine_seconds']<=1800;write(R/'CENSUS_MACHINE_ACCOUNT1015.json',account)
 # Preserve the as-run draft before adding explicit capped-rank bookkeeping.
 full=G/'REQUEST_DRAFT_1015_FULL.json';saved=G/'REQUEST_DRAFT_1015_AS_RUN_FULL.json'
 if not saved.exists():shutil.copy2(full,saved)
 drafts=read(full)
 for d in drafts:
  capped=[dict(name=r['name'],rank=r.get('rank'),kind=r['kind'],index=r.get('index'))for r in rows if r.get('arm')==d['id']and not r['exhaustive']]
  d.update(capped_submitted_ranks=capped,capped_submitted_calls=len(capped),capped_ranks_are_not_automatically_retried=True)
 old=ROOT/'results/tolerant_gate98_1011_20261104/generated/EYE_INPUT1011.json'
 write(full,drafts);write(R/'REQUEST_DRAFT_1015.json',dict(unsubmitted=True,arms=[{k:v for k,v in d.items()if k not in ['remaining','remaining_null_jobs']}for d in drafts],bulk_path=str(full.relative_to(ROOT)),bulk_sha256=sha(full),as_run_bulk_sha256=sha(saved),stage1_remainder_remaining_calls=0,submitted_jobs=0,model='M61_A4',engine_path=str((G/'engine').relative_to(ROOT)),engine_sha256=sha(G/'engine'),eye_packet_path=str(old.relative_to(ROOT)),eye_packet_sha256=sha(old),eye_protocol_sha256=sha(R/'EYE_RUN1015.json'),gate_admission_sha256=sha(R/'GATE_ADMISSION1015.json'),null_jobs_path=str((G/'EYE_NULL_JOBS1015.json').relative_to(ROOT)),null_jobs_sha256=sha(G/'EYE_NULL_JOBS1015.json'),null_certificates_sha256=sha(R/'EYE_NULL_CERTIFICATES1015.json'),proposed_workers=2,seconds_per_call=60,two_worker_estimates_are_wall_hours=True))
 # Any capped Eye entry stays UNKNOWN even if every menu rank was started.
 audit=[]
 for a in read(R/'EYE_RESULT1015.json')['arms']:
  rr=[r for r in rows if r.get('arm')==a['id']];status=a['status']
  if status=='EYE_EMPTY'and any(not r['exhaustive']for r in rr):status='MENU_FINISHED_WITH_UNKNOWN_CAPS'
  groups={k:dict(calls=sum(r['kind']==k for r in rr),hit_entries=sum(r['kind']==k and bool(r['hits'])for r in rr),keys=sum(r['hits']for r in rr if r['kind']==k),caps=sum(not r['exhaustive']for r in rr if r['kind']==k))for k in ['real','D1','D2']}
  for g in groups.values():g['hit_rate']=g['hit_entries']/g['calls']if g['calls']else None
  audit.append(dict(id=a['id'],reported_status=a['status'],audited_status=status,keys=sum(r['hits']for r in rr),caps=sum(not r['exhaustive']for r in rr),groups=groups))
 write(R/'EYE_DISPOSITION_AUDIT1015.json',dict(arms=audit,original_results_preserved=True))
 shards=[]
 for p in sorted(R.glob('*OUTPUT_SEAL1015*.json')):
  if p.stat().st_size<=850000:continue
  obj=read(p)
  if 'outputs'not in obj:continue
  archive=G/'full_seals'/p.name;archive.parent.mkdir(exist_ok=True);shutil.copy2(p,archive);pieces=[]
  for i in range(0,len(obj['outputs']),1000):
   part=p.with_name(p.stem+f'_{i//1000:03d}.json');write(part,dict(outputs=obj['outputs'][i:i+1000],original_seal_sha256=sha(archive)));pieces.append(dict(path=str(part.relative_to(ROOT)),sha256=sha(part)))
  write(p,dict(outputs_count=len(obj['outputs']),shards=pieces,full_ignored_path=str(archive.relative_to(ROOT)),full_sha256=sha(archive)));shards.append(dict(path=str(p.relative_to(ROOT)),parts=len(pieces)))
 write(R/'SEAL_PACKAGING1015.json',dict(shards=shards,all_original_output_seals_preserved=True));clock('stage6_prepare_checkpoint',capped_menu_calls=sum(d['capped_submitted_calls']for d in drafts),sharded_seals=len(shards))

def manifest():
 clock('stage6_manifest_before');dest=G/'GENERATED_MANIFEST_FULL1015.json';files=[]
 for p in sorted(G.rglob('*')):
  if p==dest or not p.is_file()or p.is_symlink():continue
  files.append(dict(path=str(p.relative_to(G)),bytes=p.stat().st_size,sha256=sha(p)))
 write(dest,dict(files=files,scope='Only step1015-owned generated files; no outside traversal',regenerate='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/tt1015_reproduce.py --census'))
 groups=collections.Counter();sizes=collections.Counter()
 for f in files:
  cat=f['path'].split('/')[0];groups[cat]+=1;sizes[cat]+=f['bytes']
 write(R/'GENERATED_MANIFEST1015.json',dict(full_path=str(dest.relative_to(ROOT)),sha256=sha(dest),bytes=dest.stat().st_size,files=len(files),total_bytes=sum(f['bytes']for f in files),category_counts=dict(groups),category_bytes=dict(sizes),seeds='1015xxxxxx; frozen recipes and protocols committed',dependencies='Python3.12,NumPy,clang++; no installs',regenerate='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/tt1015_reproduce.py --census',eye_replay_not_automatic=True));clock('stage6_manifest_checkpoint',files=len(files),bytes=sum(f['bytes']for f in files))

def ledger():
 s=read(R/'SUMMARY1015.json');eye=s['eye'];arms=eye['arms'];nexttask=('Run the gate-admitted frozen1015 remainder with the packaged settings and exact pending ranks.'if s['eligible_request_calls']else'Finish exact tolerant counts in the remaining source cells using a smaller tuple representation.')
 moved=len(s['newly_compatible_cells'])
 sentences=['We finished all 1,153 remaining old guesses, and none produced an Eye key.',f'The tolerant checks found valid openings in all 98 source cells, including {moved} that earlier literal checks rejected.','The exact counter finished 37 cells; 61 full counts remain unfinished at its fixed budget.',f'Both fresh recovery tests passed 4 of 4 made-up puzzles, and the later Eye calls produced {sum(a["keys"]for a in arms)} keys.','The remaining frozen work is packaged with exact ranks and unchanged rules.']
 rows=[('1015-remainder','The unchanged tolerant A30 consumer can finish its original frozen menu.','953real+200decoys; old four parents/400null calls retained.','NOTHING;1153/1153EMPTY,0keys/caps;decoys0/200;oldA30armcomplete.'),('1015-counter','One paid substitution/path admits natural openings rejected by the literal tree.','98literal e0replays;28complete small sets;3faults;8injected plants+D1;30worker-minute census.','UNCLEAR;98/98literal counts agree;all98e1compatible,84new;37exactcounts/61UNKNOWN;71823subset cribs;4000selected real cribs each need paid correction.'),('1015-gates','Fresh one-interval natural-window plants calibrate the new menu construction.','4newbooks/alphabet;21guesses/plant;2matched parents/plant;60s/call.','UNCLEAR / PASS;A27andA30each4/4;496/496negativesEMPTY,0negativekeys/caps;no failed-gate retry.')]
 for a in arms:rows.append((f'1015-eye-A{a["A"]}','Fresh parent nulls admit one frozen tolerant natural-menu sweep.','2000real+2000D1+200D2;40machine minutes/alphabet including nulls.',f'NOTHING on exhausted calls;real/D1/D2calls{a["real_calls"]}/{a["D1_calls"]}/{a["D2_calls"]};keys{a["keys"]};caps{a["caps"]};{a["status"]};unrun ranks retained, no exclusion.'))
 block='## Daily summary — November 4, 2026 (UTC), step1015\n\n'+'\n'.join(sentences)+'\n\n## Step1015 — Tolerant natural windows\n\n|Date/tier/ID|Hypothesis and expected observation|Test|Result and limits|\n|---|---|---|---|\n'
 for ident,hyp,test,result in rows:
  if ident=='1015-counter':result=result.replace('84new',str(moved)+'new')
  block+=f'|2026-11-04 / Tier1 / {ident}|{hyp}|{test}|{result}|\n'
 block+='\n[Report](TOLERANT_WINDOWS_20261104.md); compact receipts: results/tolerant_windows_1015_20261104/. No readable Eye text or cipher SIGNAL.\n\nNEXT: '+nexttask+'\n\n<!-- END_STEP1015 -->\n\n'
 p=ROOT/'notes/IDEAS.md';old=p.read_text()
 if old.startswith('## Daily summary — November 4, 2026 (UTC), step1015')and'<!-- END_STEP1015 -->'in old:old=old.split('<!-- END_STEP1015 -->',1)[1].lstrip()
 p.write_text(block+old)
 (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**Step1015: tolerant natural windows; no readable Eye text appeared.**\n\nThe old A30 remainder finished all 953 real and 200 decoy calls empty. Tolerant checks prove all 98 source cells compatible, including '+str(moved)+' formerly rejected cells; 37 exact e1 counts finished and 61 remain unknown. Both fresh gates passed 4/4 with all 496 negative calls empty. The frozen Eye runs completed '+f'{sum(a["calls"]for a in arms):,}'+' menu calls, with '+str(sum(a['keys']for a in arms))+' keys and '+str(sum(a['caps']for a in arms))+' caps; '+f'{s["eligible_request_calls"]:,}'+' eligible calls remain unsubmitted.\n\nDetails: [report](notes/TOLERANT_WINDOWS_20261104.md), [recount](results/tolerant_windows_1015_20261104/RECOUNT1015.json), [ledger](notes/IDEAS.md), [research map](research-map.html). Folded lane work covers [language naming](notes/LANGUAGE_GUIDED_NAMING_20261104.md), [form gates](notes/MARATHON74_GATES_20261104.md), [tolerant forms](notes/TOLERANT_FORMS_20261104.md), [relation forms](notes/RELATION_FORMS_20261104.md), and [hybrid progress](notes/HYBRID_NAMING_20261104.md). The owner 98% plus proven-equivalence rule and historical results are preserved.\n\nNEXT: '+nexttask+'\n')
 write(R/'NEXT1015.json',dict(task=nexttask));clock('stage6_ledger_checkpoint',eligible_remaining=s['eligible_request_calls'])

if __name__=='__main__':
 if '--prepare'in sys.argv:prepare()
 elif '--manifest'in sys.argv:manifest()
 elif '--ledger'in sys.argv:ledger()

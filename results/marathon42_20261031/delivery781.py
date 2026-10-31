print('781_DELIVERY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
import copy,subprocess,pty,tty,errno,runpy

def git(*args):
 """All task Git invocations have explicit caps and their own real TTY."""
 master,slave=pty.openpty();tty.setraw(slave)
 env=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_PAGER='cat')
 p=subprocess.Popen(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0','-c','color.ui=false',*args],cwd=ROOT,stdin=slave,stdout=slave,stderr=slave,env=env);os.close(slave);chunks=[]
 try:
  while True:
   try:b=os.read(master,65536)
   except OSError as e:
    if e.errno==errno.EIO:break
    raise
   if not b:break
   chunks.append(b)
 finally:os.close(master)
 rc=p.wait();out=b''.join(chunks)
 if rc:raise RuntimeError(('git',args,rc,out.decode(errors='replace')[-4000:]))
 return out

def package():
 clock('delivery_package_before',delivery=True)
 # Formatting is performed after the scientific seal; canonical objects stay exact.
 changed=[]
 for p in sorted(D.glob('*.json')):
  if p.name in ['CONTROL_LEDGER.json','SCIENTIFIC_CLOSEOUT.json'] or p.stat().st_size<65536:continue
  raw=p.read_bytes();v=json.loads(raw);before=digest(v);p.write_text(canon(v)+'\n');assert digest(read(p))==before
  changed.append(dict(path=p.name,old_bytes=len(raw),new_bytes=p.stat().st_size,canonical_sha256=before))
 scientific=read(D/'SCIENTIFIC_CLOSEOUT.json')
 for name,h in scientific['canonical_results'].items():assert digest(read(D/name))==h,name
 from decision781 import write_ledger,finalize,renderer
 labels=read(D/'FINAL_LABEL.json')['laws'];checks=[]
 delivery=state();delivery['formatting_repairs']=1
 save('DELIVERY_CONTROL_LEDGER.json',delivery);(D/'DELIVERY_CONTROL_LEDGER.sha256').write_text(sha(D/'DELIVERY_CONTROL_LEDGER.json')+'\n')
 for law,ms in labels.items():
  for machine,old in ms.items():
   original=G/'final_ledgers'/law/machine
   s=read(original/'CONTROL_LEDGER.json');s['formatting_repairs']=1
   folder=G/'delivery_ledgers'/law/machine;write_ledger(folder,s)
   new=finalize(old['primitive'],folder);assert new==old['verdict'];assert renderer(old['primitive'],new)==(original/'CELL.txt').read_text()
   s['failed_control']=False;write_ledger(folder/'numeric_only',s);assert finalize(old['primitive'],folder/'numeric_only')=='NO_TEXT'
   checks.append(dict(law=law,machine=machine,label=new,renderer_identical=True,without_order_failure='NO_TEXT'))
 save('FORMAT_REPAIR1.json',dict(kind='FORMATTING_ONLY',repairs=1,canonical_values_unchanged=True,files=changed,scientific_seal_preserved=True,finalizer_replayed_from_authenticated_ledgers=checks,original_scientific_ledgers_preserved=True))
 pins=read(D/'PINS.json');assert all(sha(ROOT/q['path'])==q['sha256'] for q in pins['files'])
 files=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file() or any(a in {'tmp','cache','__pycache__','delivery_ledgers'} for a in p.relative_to(G).parts):continue
  # Heartbeats and launch logs remain live during administration; immutable data
  # and completed watch receipts are sufficient for the scientific bulk manifest.
  if p.suffix in {'.cpu','.log'} or p.name.endswith('.watch.json') or p.name.startswith('delivery'):continue
  h=hashlib.sha256()
  with p.open('rb') as f:
   while b:=f.read(1048576):h.update(b)
  files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=h.hexdigest()))
 (D/'GENERATED_MANIFEST.json').write_text(canon(dict(scope='Own clone only; scientific immutable bulk, native binaries and retired cohorts. No other-clone bulk copied.',files=files,total_bytes=sum(q['bytes'] for q in files)))+'\n')
 stalls=D/'STARTUP_STALLS.jsonl';n=sum(1 for _ in stalls.open()) if stalls.exists() else 0;assert n==0
 watches=[]
 for p in sorted(G.glob('*.watch.json')):
  if p.name.startswith('delivery'):continue
  watches.append(dict(path=p.name,**read(p)))
 save('PRESERVATION_AND_RUNTIME.json',dict(clock=clock('delivery_package_after',delivery=True),historical_pins_unchanged=True,pinned_files=len(pins['files']),scientific_canonical_seal_preserved=True,STARTUP_STALL=n,logic_repairs=2,no_value_repairs=1,formatting_repairs=1,no_raw_eye_read=True,no_779_780_note_or_result_content_read=True,pending_only_at_delivery=True,qualifications=['Workers first started95.7s after clock, not literally time zero.','Early supervisor cleanup lacked child-exit acknowledgment; brief early retry overlap cannot be excluded.','Initial compiler temporary placement not certified.','Validation preparation and rebuild exceeded nominal20-minute stage allocation, within total4h.'],completed_watches=watches))
 note=ROOT/'notes/MARATHON42_20261031.md';text=note.read_text().replace('|Saved cell|n|median heldout |M error||median |largest error||central95 error M / largest|detected≤5 given plain≤5|','|Saved cell|n|median heldout M error|median heldout largest error|central95 error M / largest|detected≤5 given plain≤5|').replace('rejected24-letter','rejected 24-letter')
 text=text.replace('compact formatting is recorded separately at delivery.','one formatting-only JSON compaction, with canonical values, finalizer labels and renderers proved identical in FORMAT_REPAIR1.json.')
 text=text.replace('Delivery folds pending rows administratively, updates the existing map node, runs map tests and staged artifact budget, commits and pushes.','Delivery folds pending rows administratively, updates the existing map node, runs map tests and staged artifact budget, commits and pushes. The scientific seal predates every pending-row read. The immutable local bulk manifest, preservation audit and delivery control ledger are retained with the compact receipts.')
 note.write_text(text)
 print(canon(dict(formatting_files=len(changed),manifest_files=len(files),manifest_bytes=sum(q['bytes'] for q in files),largest_json=max(p.stat().st_size for p in D.glob('*.json')))),flush=True)

def ledger():
 clock('delivery_ledger_before',delivery=True)
 path=ROOT/'notes/IDEAS.md';old=path.read_text();catalog=read(D/'CATALOG.json');c=read(D/'CENSUS_BRIEF.json');selected={q['law'] for q in read(D/'MENU.json')['selected']}
 summary='\n'.join([
 'The Eye messages remain unreadable.',
 'Twelve public-text writing recipes were tested without being told where the real repeats occur, and six were new extensions in this study.',
 'Forms with shared labels and circulating quotations sometimes produced the desired small groups, but they rejected too many proposed messages and usually supplied too few same-clock ties.',
 'Every planned main sample finished and the independent numerical checks passed, while a late required control rehearsal prevents any change to the research ranking.',
 'The study gives no key, no permission to fit the real messages, and no evidence that its assumed writing recipes describe them.'
 ])
 # Previous five-sentence daily summary is preserved in the following historical
 # record rather than silently mixed into the new daily explanation.
 first=old.find('<!--');historical=old[first:] if first>=0 else old
 block=['<!-- marathon42 step781 -->','## Step781 — Marathon42: source recipes without the repeat map','','|Date / Tier / ID|Hypothesis and frozen test|Result and numerical scope|','|---|---|---|']
 for q in catalog['laws']:
  law=q['id'];v=c['laws'][law];f=v['source_filter'];run='MAIN3072 per machine plus1536 own nulls per machine' if law in selected else 'CIPHER NOT_RUN: not in the two-law menu'
  algorithm=q['algorithm'].replace('|','/');near=q['nearest'].replace('|','/')
  block.append(f"|2026-10-31 /Tier1 /781-{law}|{algorithm} Scoped new:{q['scoped_new']}; nearest:{near}.|A0/A3={v['A0']['k']}/{v['A3']['k']} of2048; source failures{f['no24_failures']}/{f['attempts']}; NO_TEXT (>2%). {run}. Formal FAILED_CONTROL; late integrated adapter. [Report](MARATHON42_20261031.md).|")
 block += [
 '|2026-10-31 /Tier1 /781-saved-screen|Plaintext maximal-run census at settles0/3 predicts fixed-machine merged windows and largest class on held-out saved blocks.|2560 saved blocks; frozen R/J shifts+20/+5 and+22/+7. Natural M median absolute error1; largest errors3/2 with broad tails. One repeated24-string suffices in173/256 sources,83 require chaining. Prose5120 counts and giant-overlap counts confirmed; FI capacity7407 corrects7406.|',
 '|2026-10-31 /Tier1 /781-controls|Production counters, joins, finalizer and separate physical/source/detector validations preserve the frozen card.|FAILED_CONTROL: full joined-row integration rehearsal late. Instrument60:7 p6.640184e-12 and169:14 p2.890691e-35 passes. Four main primary cells3072 each, baselines3072 each, nulls1536 each;24576 rows complete. All18432 originals/18929664 characters,6144 nulls and9216 sources replay. Source drops6580/9652, no-value0,STARTUP_STALL0; logic2/no-value1/format1 repairs. No family score, SIGNAL or Eye run.|',
 '|2026-10-31 /Tier1 /781-main|Forms and circulation on unchanged K0/R63, with matched baseline prose and own nulls.|Form CMm5=11/10; circulation3/3; baselines0/0 of3072; form own nulls3/1 and circulation own nulls0/1 of1536. Main source rejection27.207%/17.271%; independently NO_TEXT. No cell beats its own null at paired p<.01. Raw ties/S2 and confinement remain wrong. Full intervals and paired p values in the report; all results descriptive after late control failure.|'
 ]
 for q in read(D/'UNBUILT_IDEAS.json')['ideas']:
  block.append(f"|2026-10-31 /Tier1 /781-{q['id']}|{q['algorithm'].replace('|','/')} Nearest:{q['nearest']}.|UNBUILT/UNTESTED;{q['minutes']}min;subjective plausibility{q['subjective_plausibility']};cheapness-times-plausibility{q['cheapness_times_plausibility']:.3f};0 empirical credit.|")
 block += ['','No ranking change, Tier2 promotion, removed key bits, recovery credit or Eye run. The 98%-plus-proven-equivalence owner gate is unchanged. One best NEXT is the source-only rejected-run ancestry audit; it is not started.','']
 pending=[];folds=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_text();pending.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
  # Preserve verbatim content and every qualification; pending files are expressly
  # authorized delivery inputs, including779/780. No linked study is opened.
  folds.extend(['',f'<!-- delivery781 fold: {p.name} -->',f'## Delivery781 handoff — {p.stem}','',raw.rstrip(),''])
  p.unlink()
 path.write_text(summary+'\n\n'+'\n'.join(block)+'\n'+historical.rstrip()+'\n'+'\n'.join(folds)+'\n')
 save('PENDING_FOLD.json',dict(clock=clock('delivery_pending_fold_after',delivery=True),scientific_seal=sha(D/'SCIENTIFIC_CLOSEOUT.json'),paths=pending,verbatim=True,administrative_only=True,linked_779_780_studies_not_opened=True))
 p=ROOT/'data/research-map.json';m=read(p);n=next(q for q in m['nodes'] if q['id']=='k0-source-side-lateness')
 n['observed']+=' Step781 Marathon42:12 map-free source recipes/6 scoped new,26624 accepted source-census objects. Selected form/circulation A3=316/158 of2048; all12 factories exceed2% source rejection. Main complete: four primary and two baseline cells3072 each, four own nulls1536 each; CMm5 form11/10,circulation3/3,prose0/0; form null3/1,circulation null0/1. No cell beats its own null at paired p<.01. Formal FAILED_CONTROL for late integrated row-adapter rehearsal; independently NO_TEXT. Saved prose counts confirmed; FI repeated24-string capacity7407 corrects7406.'
 n['limits']+=' Step781 uses only the published opening tree/body lengths and public books in new sources, not map coordinates; shape/card thresholds remain exposed and post hoc. No score after late controls or source failures; no Eye read/hash/fit, solver, key bits or recovery credit. Validation and quotas complete, with startup/concurrency/compiler-temp/timing qualifications explicit in its report. Source census book weights differ from balanced main. Both no-value and source-failure rates are separate authenticated ledger inputs.'
 n['next']='Trace rejected24-letter source runs to inherited openings versus quotation placement using sealed synthetic seed replays, before another source-law cipher cohort.'
 for path,label in [('notes/MARATHON42_20261031.md','Step781 map-free writing census, complete main and failed control qualification'),('results/marathon42_20261031/FINAL_LABEL.json','Authenticated formal labels and separate NO_TEXT obstruction'),('results/marathon42_20261031/EMPTY_REBUILD.json','Independent canonical rebuild and row-count assertions')]:
  if not any(e['path']==path for e in n['evidence']):n['evidence'].append(dict(path=path,label=label))
 m['history'].insert(0,dict(date='2026-10-31',summary='Step781 Marathon42:12 public-source recipes,6 scoped new; source census26624,main24576 blocks. Formal FAILED_CONTROL: integrated end-to-end control rehearsal late; independently all12 factoriesNO_TEXT. Complete physical/source/null/detector validation. No score or Eye run. Pending779/780 rows folded verbatim after scientific seal, administrative only.'))
 p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
 clock('delivery_ledger_after',delivery=True,pending=len(pending),laws=len(catalog['laws']))

def budget():
 clock('delivery_artifact_budget_before',delivery=True)
 ns=runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='artifact_budget781')
 ns['main'].__globals__['git']=git
 rc=ns['main']();assert rc==0
 save('ARTIFACT_BUDGET.json',dict(status='PASS',checker='scripts/check_artifact_budget.py',git='Explicit per-command pack/index threads1, maintenance/gc off; real TTY',scope='Staged results metadata only',clock=clock('delivery_artifact_budget_after',delivery=True)))

def buildmap():
 clock('delivery_map_before',delivery=True)
 sys.argv=['scripts/build_research_map.py'];runpy.run_path(str(ROOT/'scripts/build_research_map.py'),run_name='__main__')
 clock('delivery_map_after',delivery=True)

def budgetcheck():
 ns=runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='artifact_budget781_final')
 ns['main'].__globals__['git']=git
 assert ns['main']()==0

if __name__=='__main__':
 {'package':package,'ledger':ledger,'budget':budget,'map':buildmap,'budgetcheck':budgetcheck}[sys.argv[1]]()

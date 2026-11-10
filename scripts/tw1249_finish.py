"""Compact research note, preservation/resource checks, lane-one ledger and manifest."""
from tw1249_campaign import *
def rng(values):
 values=[x for x in values if x is not None]
 if not values:return '—'
 return str(min(values)) if min(values)==max(values) else f'{min(values)}–{max(values)}'
def main():
 clock('closeout_begin',True);old=read(R/'LADDER_old1249.json');new=read(R/'LADDER_new1249.json');an=read(R/'ANATOMY1249.json');controls=read(R/'CONTROLS1249.json');nov=read(R/'NOVELTY1249.json');pres=[]
 for p in read(R/'PINS1249.json')['pins']:
  actual=pin(ROOT/p['path']);assert actual['sha256']==p['sha256'] and actual['bytes']==p['bytes'];pres.append(dict(path=p['path'],unchanged=True))
 for p in read(R/'FREEZE_old1249.json')['solver']:assert pin(ROOT/p['path'])==p
 for p in read(R/'FREEZE_new1249.json')['solver']:assert pin(ROOT/p['path'])==p
 for name in ('worker','campaign','orchestration'):
  p=read(R/'FREEZE_new1249.json')[name];assert pin(ROOT/p['path'])==p
 assert pin(ROOT/'scripts/tw1249_common.py')==read(R/'RUNTIME1249.json')['common']
 audits=[]
 for sp in sorted(R.glob('SEAL_*.json')):
  s=read(sp)
  for row in s['rows']:
   assert pin(ROOT/row['output']['path'])==row['output'];out=read(ROOT/row['output']['path']);case=next(c for c in read(R/('INPUTS_'+sp.stem[5:]+'.json'))['cases'] if c['tag']==row['tag']);p=read(ROOT/case['input']['path'])
   for key in out['keys']:model.verify(p,key)
   audits.append(dict(tag=row['tag'],keys=len(out['keys']),seal_matches=True,physical_pull_decode_replay=True))
 events=[json.loads(s) for s in (R/'CHILDREN1249.jsonl').read_text().splitlines()];active=set();maxworkers=0
 for e in events:
  if e['event']=='launch':assert e['pid'] not in active;active.add(e['pid']);maxworkers=max(maxworkers,len(active))
  elif e['event']=='reap':assert e['pid'] in active;active.remove(e['pid'])
 assert not active and maxworkers<=2
 dump('AUDIT1249',dict(utc=utc(),preservation=pres,selected_outputs=audits,matched_child_launches_reaps=len(events)//2,max_solver_workers=maxworkers,live_helpers=0,no_Eye_access=True,initial_discovery_scope='Initial filename-only task-glob discovery included results/generated roots, broader than the exact-path convention; no private fixture or historical answer contents were opened or hashed. All subsequent content reads used exact task-related paths.'))
 # Rebuild the exact deterministic synthetic input/answer packets, without opening answers.
 replay=[]
 for cp in sorted(R.glob('INPUTS_*.json')):
  c=read(cp);made=[];packets=[]
  for case in c['cases']:
   if case['type']!='plant':continue
   p,a=model.plant(case['language'],case['seed'],kind='S3');hidden=set(read(R/'PROTOCOL1249.json')['unknown_order'][:c['k']])
   if c['phase']=='Tpilot':p.update(crib=a['plaintext'],fixed_actions={'0':a['T'][0]},cap=c['cap'])
   else:p.update(crib=a['plaintext'],fixed_q=a['q'],fixed_actions={str(j):row for j,row in enumerate(a['T']) if j not in hidden},cap=c['cap'],fold_words=True,engine='matrix')
   assert p==read(ROOT/case['input']['path']);assert sha((json.dumps(a,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())==case['answer']['sha256'];made.append(case['tag']);packets.append(p)
  for j,case in enumerate(x for x in c['cases'] if x['type']=='null'):
   cert=read(ROOT/case['certificate']['path']);p,got=model.matched_null(packets[(0,2)[j]],cert['seed']);assert got==cert and p==read(ROOT/case['input']['path']);made.append(case['tag'])
  replay.append(dict(name=c['name'],replayed=made))
 dump('REPRODUCTION1249',dict(utc=utc(),cohorts=replay,command=PY+' -B scripts/tw1249_finish.py',sources=pin(R/'SOURCES1249.json')))
 # Finish all lane-one pending ledger rows, including rows arriving after setup.
 ledger=(ROOT/'notes/IDEAS.md').read_text();fold=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')) if (ROOT/'notes/pending').exists() else []:
  b=p.read_bytes();ledger+='\n\n<!-- FOLDED1249 '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');p.unlink();fold.append(str(p.relative_to(ROOT)))
 dump('LEDGER_FOLD_FINAL1249',dict(utc=utc(),paths=fold))
 table='|Solver|k* (tested full cohorts)|Pilot successes by k|Full cohort: plants; readable nulls|\n|---|---:|---|---|\n'
 for d in (old,new):
  pilot=', '.join(f'{k}: {v}/2' for k,v in sorted(d['pilot_grades'].items(),key=lambda z:int(z[0])));full='; '.join(f"k{x['k']}: {x['owner']}/4; {x['null_readable']}/2" for x in d['full']) or 'none: k1 pilot capped';label='1245 folded matrix SAT' if d['engine']=='old' else 'chronological array SMT';table+=f"|{label}|{d['kstar'] or 'none established'}|{pilot}|{full}|\n"
 at='|Unknown letter|Uses|Root pinned rows (lower bound)|Rows queried on planted paths|One-move equivalent completions|Longest repeat gap|\n|---|---:|---:|---:|---:|---:|\n'
 for x in read(R/'PROTOCOL1249.json')['unknown_order'][:an['level']]:
  rr=[r for r in an['rows'] if r['letter_index']==x];at+=f"|{'space' if x==26 else chr(97+x)}|{rng([r['occurrences'] for r in rr])}|{rng([r['entailed_numeric_rows_lower_bound'] for r in rr])}|{rng([r['planted_route_queried_rows'] for r in rr])}|{rng([r['conditionally_equivalent_move_count'] for r in rr])}|{rng([r['repeat_gap_max'] for r in rr])}|\n"
 booktext='; '.join(str(b['book'])+' (*'+b['title']+'*)' for b in read(R/'SOURCES1249.json')['books'])
 new_result=f"found valid moves at {new['kstar']} missing moves" if new['kstar'] else 'did not finish any tested level within its budget'
 summary=f"With all practice text and card names given, the older program found valid moves with {old['kstar']} letter moves missing, while the new program {new_result}.\nThese practice results do not reduce the amount of text needed for the full puzzle.\nThe diagnosis separates unused letter moves that have many valid choices from interacting moves that make the search expensive.\nEvery accepted practice key reproduces all nine messages exactly, and all recovery-cohort outputs were sealed before grading.\nNo readable Eye text appeared because no real Eye message was read or fitted."
 ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1249 -->.*?<!-- END_DAILY_STEP1249 -->','<!-- BEGIN_DAILY_STEP1249 -->\n## Daily summary — November 10, 2026, step 1249\n\n'+summary+'\n<!-- END_DAILY_STEP1249 -->',ledger,flags=re.S)
 rows='\n\n<!-- BEGIN_TCWALL1249 -->\n### TCWALL — step1249\n\n|Tier1 idea|Test|Result and scope|\n|---|---|---|\n'
 rows+=f"|Known-move wall in folded1245|Fresh bilingual nested k=1,2,4,8,16 pilots; full4+2cohorts at frontier and next level.|UNCLEAR for family exclusion; k*={old['kstar']} among completed full cohorts. [Report](TCWALL_20261110.md).|\n"
 rows+=f"|Persistent-array chronological deck solver|All observations constrain explicit time states; fresh controls then same ladder.|UNCLEAR; k*={new['kstar'] or 'not established'}; controls {controls['status']}. No gate or Eye permission.|\n"
 rows+='\n|Date|Step|Solver|Family version|Known letters needed|Budget|\n|---|---:|---|---|---|---|\n'
 rows+=f"|2026-11-10|1249|folded1245 / array deck|TC/K0 component, k*={old['kstar']} / {new['kstar'] or 'none established'}; names supplied|Whole text supplied (98–136/body; 1,027 total); full-family minimum remains unestablished|300s pilot; 600s full call, 2 workers|\n<!-- END_TCWALL1249 -->\n"
 if '<!-- BEGIN_TCWALL1249 -->' not in ledger:ledger+=rows
 (ROOT/'notes/IDEAS.md').write_text(ledger)
 timing='–'.join(f'{v:.2f}' for v in [min(r['setup_replay_seconds'] for r in an['setup_replay']),max(r['setup_replay_seconds'] for r in an['setup_replay'])]);activated=rng([r['activated_observations'] for r in an['coupling']]);elapsed=clock('report',True)
 next_task='Test a frozen space-move ablation at k=16 with the 1245 solver on fresh bilingual cohorts.' if new['kstar']<16 else 'Test the next unpowered TC/K0 rung on fresh bilingual plants using the frozen strongest solver.'
 profile=read(R/'TIMING_PROFILE1249.json');totals=collections.Counter()
 for row in profile['rows']:totals.update(row['seconds_by_phase'])
 measured=sum(row['seconds'] for row in profile['rows']);totals['other/model-copy/serialization']=measured-sum(totals.values());timing_text=', '.join(f'{k}: {100*v/measured:.1f}%' for k,v in totals.items());witness=read(R/'SYMBOLIC_WITNESS1249.json')
 new_rows=[]
 for gp in sorted(R.glob('GRADE_new_k*_*.json')):
  gr=read(gp)
  for rr in read(R/('SEAL_'+gr['name']+'.json'))['rows']:
   progress=rr['progress'];ss=progress.get('solver',{});new_rows.append(dict(tag=rr['tag'],observations=progress.get('activated_observations'),array_read_over_write_axioms=ss.get('array ax2'),seconds=rr['seconds']))
 dump('NEW_DIAGNOSIS1249',dict(utc=utc(),rows=new_rows,full_symbolic_witness=pin(R/'SYMBOLIC_WITNESS1249.json'),no_regrading=True))
 note=f"""# TCWALL — step1249, lane1

**k*={old['kstar']} for folded 1245; k*={new['kstar'] or 'not established'} for the new persistent-array deck solver**, among completed fresh four-plant/two-null cohorts. The receipts use zero as a sentinel for no powered cohort. The full-family known-letter minimum does not move: these tests supply whole text and card names. No Eye input was read, hashed or fitted; no gate or readable Eye text.

{table}
Start **2026-11-10T11:11:15Z**; checkpoint {utc()}; charged elapsed {elapsed:.1f}s of14,400. The nonsleeping Mac's UTC elapsed is conservatively charged. Each solver child is timed, foreground-owned and reaped; at most two single-thread solver workers. Call budgets include imports, construction and replay, with15s reserved for output. Research reserves15minutes for closeout. No detached job, external post, other-process intervention, settings change, installation, private fixture or historical answer access.

## Frozen comparison

1245 source/fixture/contracts are pinned to3eadf6ec0. We selected its matrix-word SAT plus inverse-transition folding because it exposes entailed numeric action rows before lazy gate expansion. No other1245mechanism is added. Unknown moves follow the frozen nested indices `[4,25,19,16,14,9,13,23,8,21,18,10,26,15,7,1,11,24,3,22,2,20,12,17,5,6]`, a fixed common/rare mix shared by EN/FI; move0is always identity. The remaining moves and all1,027letters/card names are supplied. Pilots start at4and bisect/expand; both must solve. Full cohorts require3/4at98%plus certified equivalence and exact legal full-message re-encryption, with no legal null output (a conservative readable-null rule). Because text is supplied, successful outputs are exact1,027/1,027. All outputs are hash-sealed before answers are opened; separation is procedural, not OS blinding. Seeds, settings and success rules precede plants.

Fresh exact-ID development works: {booktext}. Finnish sources pass Finnish-versus-Swedish word checks. Whole-title/ID freshness is audited; no author independence or cross-catalog collection-disjointness claim. Public paragraphs undergo the frozen A27 accent fold and explicit S3 copied-source projection, so these are patched prose, not untouched natural messages. Discovery is optional and omitted to preserve the main ladder budget. Paired24-swap nulls preserve source windows/borders, first49, histograms and no doubles; they are not asserted full legal model draws.

## First-wall anatomy and new design

The first failing tested level is **k={an['level']}**. Ranges below span its completed plants, including pilots. Root pinned rows are sound entailed lower bounds, not a complete joint identifiability proof. Queried rows and equivalent completion counts condition on all other planted moves and their paths; an unused or unqueried move can vary legally without changing ciphertext. Thus missing original moves do not automatically mean recovery failure.

{at}
Setup-only replays take {timing} seconds, under 1% of the full search budget; this estimates the original construction/search split. The old search activated {activated} of 1,027 observations. Failures span mixed-unknown runs of 8–15 characters, and no pair is mutually always adjacent. All six cases fail, so this cohort cannot establish a correlation with repeat gaps or isolate a causal pair. The unused z move has 5,606,956 legal equivalent choices; that ambiguity is allowed. The design target is to connect mixed-letter stretches using all observations at once.

Two post-ladder 30-second instrumented replays split frozen 1245 time as {timing_text}. These timings are diagnostics, not a regrade or an exact extrapolation to 600 seconds. The new solver instantiates all 1,027 observations but spends its caps in array read-over-write/arithmetic case splitting. Four additional full-size tests pin all 26 moves through its symbolic parameter branches and pass ({witness['characters']:,} characters), confirming feasible symbolic witnesses. Its one-move CAPPED result is a search-performance wall, not a proved identifiability failure or UNSAT claim.

NOVELTY1249 was pushed before new solver code. The new solver represents chronological decks by persistent SMT arrays in rotating coordinates. Each move is two exact array swaps (or identity), with every emission asserted before search. Array operations follow [Z3's documented Store/Select semantics](https://microsoft.github.io/z3guide/docs/theories/Arrays/). Its array/arithmetic theory learns conflicts and backjumps globally. The legal endpoint factorization is reused; the new representation replaces the prior observed-word circuits, marginal row domains, complete-action recursion and matrix-word SAT. This is repository-relative novelty. Controls: {controls.get('reduced_cases',0)} complete reduced exhaustive sets, five action censuses, {controls.get('roundtrips',0)} fresh known-key round trips and {controls.get('faults',0)} rejected faults; {controls['status']}. They establish semantics, not recovery power.

Tracked row: **2026-11-10 |1249| folded1245 / array-deck |TC/K0, k*={old['kstar']} / {new['kstar'] or 'none established'}| whole text supplied|300s pilots,600s full calls**. A powered all 26-unknown-move K result is required before the conditional T pilot; this prerequisite is not reached. No gate or Eye call. Capped search remains UNKNOWN for family exclusion.

Compact receipts: `results/tcwall_1249_20261110/`; ignored sources/inputs/answers/outputs/frozen modules/cache: `generated/tw1249/`. Exact URLs, seeds, commands and SHA-256/size manifests are retained. AGENTS.md and historical solver/fixture/contracts remain unchanged.

NEXT: {next_task}
"""
 (ROOT/'notes/TCWALL_20261110.md').write_text(note)
 manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()];dump('BULK_MANIFEST1249',dict(utc=utc(),files=manifest,bytes=sum(p['bytes'] for p in manifest),regenerate='See scripts/tw1249_*.py and PROTOCOL1249; public source URLs/seeds/hashes in SOURCES/INPUTS. No private inputs.'))
 data=read(ROOT/'data/research-map.json');node=next(n for n in data['nodes'] if n['id']=='tc-k0-unpowered-1234')
 node['description']=node['title']='TC/K0 action recovery: partial-move wall measured; full K remains unpowered /1249'
 node['entryCondition']='Owner-directed1249 TC/K0 component tests with whole synthetic text, card names and all but k moves supplied; frozen1245 law and S3 source.'
 node['observed']+=f" Step1249 fresh component k*={old['kstar']} folded1245 / {new['kstar'] or 'not established'} persistent-array deck solver; this does not power all26unknown moves or reduce the full-family known-letter minimum."
 node['evidence'].append(dict(label='TCWALL1249 sealed component ladder and failure anatomy',path='notes/TCWALL_20261110.md'))
 node['next']=next_task
 node['revisitWhen']='New owner/orchestrator direction; fresh synthetic recovery at the measured wall before broader recovery or actual-input work.'
 write(ROOT/'data/research-map.json',data)
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
 dump('FINAL1249',dict(utc=utc(),elapsed=clock('final_checkpoint',True),old=old,new=new,controls=controls['status'],no_Eye_readable=True));checkpoint('Final ladders anatomy ledger and audit',True)
if __name__=='__main__':main()

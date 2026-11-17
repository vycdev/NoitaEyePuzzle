"""Compact EMITBRANCH closeout, lane1 shared ledger, and ignored-bulk manifest."""
from em1379_run import *

def row(z,old):
 returned=z['returned'];ret='none; abstain' if returned is None else f"{returned['correct']}; S {returned['S']:.6f}; 1360 {'pass' if returned['rule1360_pass'] else 'fail'}"
 best='—' if z['best_correct'] is None else f"{z['best_correct']}/{z['worst_correct']}"
 return f"|{z['plant']}|{z['distinct_texts']}|{best}|{ret}|{z['deepest_emissions']} ({old})|{z['deepest_fixed_rows']}/{z['deepest_fixed_names']}|{z['status']}|"

def close():
 clock('close_start');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json');replay=read(R/'FINAL_REPLAY.json')
 calls=s1['calls']+s2['calls'];plants=[z for z in calls if not z['plant'].startswith('null')];nulls=[z for z in calls if z['plant'].startswith('null')]
 assert all(not z['manual_read_required'] or z.get('manual_read_verdict') for z in nulls),'Manual read sealed null return before close'
 good=[z for z in plants if z['returned'] and z['returned']['correct']>=1007];best=max((z['best_correct'] for z in plants if z['best_correct'] is not None),default=None)
 nullclean=all(z['null_clean'] for z in nulls);fifty=[z for z in s2['calls'] if not z['plant'].startswith('null')]
 handoff=len(fifty)==4 and all(z['returned'] and z['returned']['correct']>=1007 for z in fifty) and nullclean
 if handoff:
  checkpoint('FRESH_HANDOFF',status='READY_FOR_LATER_LANE3_NOT_LAUNCHED',source=pin(ROOT/'scripts/em1379_refill.cpp'),binary=pin(G/'refill'),S=[pin(S/f'S_{la}.bin') for la in ('en','fi')],known='50% per-message prefix floors,511of1027',model='W4,names unknown,29cards,27letters including space,reader floor(29x/27),row0identity,resetpermessage,emit advance then move support<=4',branching='emit; frozen 1379 METHOD_FREEZE',caps=dict(seconds=1200,frontier_states=20000,frontier_bytes=256<<20),success='At least3of4fresh2EN2FI>=1007/1027,legal allnine ciphertext-equivalence certificate,clean matched null; topS abstention gap<=.00533242768;1360>=-2.46 and sealed manual null read',source_exclusions='All1370 S training and1321 plant wholeworks/provider aliases; freeze generation before any fresh answer; no fresh/Eye input accessed here')
 else:checkpoint('HANDOFF_DECISION',status='NOT_QUALIFIED',fifty_calls=len(fifty),fifty_98=sum(bool(z['returned'] and z['returned']['correct']>=1007) for z in fifty),null_clean=nullclean)
 olddepth={'w4_en0_p75':24,'w4_fi0_p75':27,'null_p75':55,'w4_en0_p50':9,'w4_fi0_p50':62,'null_p50':55,'w4_en1_p50':0,'w4_fi1_p50':0}
 table='|Case|Texts|Best/worst /1027|Return|Emissions (1377)|Rows/names|End|\n|---|---:|---:|---|---:|---:|---|\n'+'\n'.join(row(z,olddepth[z['plant']]) for z in calls)
 comparisons=[]
 mrv_by_plant={z['plant']:z for z in s1['mrv60']+s2['mrv60']}
 for emit in calls:
  if emit['plant'] not in mrv_by_plant:continue
  mrv=mrv_by_plant[emit['plant']]
  assert emit['plant']==mrv['plant']
  comparisons.append(dict(plant=emit['plant'],emit_seconds=emit['elapsed_seconds'],mrv_seconds=mrv['elapsed_seconds'],emit_depth=emit['deepest_emissions'],mrv_depth=mrv['deepest_emissions'],emit_rows=emit['deepest_fixed_rows'],emit_names=emit['deepest_fixed_names'],mrv_rows=mrv['deepest_fixed_rows'],mrv_names=mrv['deepest_fixed_names'],emit_nodes=emit['nodes'],mrv_nodes=mrv['nodes'],emit_S_characters_per1000=emit['scored_characters_per_1000_nodes'],mrv_S_characters_per1000=mrv['scored_characters_per_1000_nodes'],emit_expanded_decided_per1000=emit['expanded_decided_per_1000_nodes'],mrv_expanded_decided_per1000=mrv['expanded_decided_per_1000_nodes'],maximum_assigned_hidden=emit['maximum_decided']))
 checkpoint('MODE_COMPARISON',rows=comparisons,definition='Scharacters per1000expanded nodes sums scored decided-character occurrences at enqueue,not distinct positions. emit counts retained letter observations; mrv counts physically traced hidden letters. Expanded-decided metric is also retained. Full-run depths compare600/1200semit with60smrv; fixed128node replay is separate.')
 ctable='|Case|Emit/MRV depth|Emit/MRV S characters per 1,000 nodes|Max assigned hidden|\n|---|---:|---:|---:|\n'+'\n'.join(f"|{z['plant']}|{z['emit_depth']}/{z['mrv_depth']}|{z['emit_S_characters_per1000']:.1f}/{z['mrv_S_characters_per1000']:.1f}|{z['maximum_assigned_hidden']}|" for z in comparisons)
 ladder=s3['ladder'];ltable='|Supplied rows|Texts|Best/worst /1027|Return|Emissions|Rows/names|End|\n|---|---:|---:|---|---:|---:|---|\n'+'\n'.join(row(dict(z,plant=z['tag']),0).replace(' (0)','') for z in ladder)
 outcome=f"{len(good)}/{len(plants)} blank-start plant calls returned at least 98%; best certified accuracy {'unavailable' if best is None else str(best)+'/1027'}"
 nexttask=('Test space-only and single-row ablations of the successful four-row W4 scaffold on these same open plants, with all names blank and the solver frozen.' if not good else 'Test the frozen emission-first W4 solver on the next harder known-prefix fraction using the same open development plants and clean-null rule.')
 if handoff:nexttask='Run the prepared frozen fresh 2 English + 2 Finnish + null W4 50% handoff in a later lane 3 long job.'
 elapsed=clock('close_report');control=read(R/'MRV_REPLAY.json')
 ixtext='Skipped: no threefold Stage1/2 depth gain.'
 if (R/'IX83.json').exists():
  ix=read(R/'IX83.json')['calls']
  ixtext='; '.join(z['tag']+': '+str(z['distinct_texts'])+' texts, '+str(z['deepest_emissions'])+' emissions, return '+str(z['returned'])+', status '+z['status'] for z in ix)+'. Both calls have 600 s ceilings and independent legal all-nine replay; null clean='+str(ix[-1]['null_clean'])+'. The saved native four-gram path was outside the read allowlist and remained unopened; the existing frozen 1379 table supplies auxiliary leaf statistics. Frozen S alone governs priority/selection; legal certification is unchanged.'
 equiv=read(R/'EQUIVALENCE_DIAGNOSTICS.json') if (R/'EQUIVALENCE_DIAGNOSTICS.json').exists() else None
 note=f'''# EMITBRANCH — step 1379, November 17, 2026

**{'No blank-start recovery: ' if not good else ''}{outcome}.** {'Fresh handoff prepared, not launched.' if handoff else 'No fresh handoff qualifies.'} No Eye input or recovery-gate credit. Capped search is UNKNOWN for family exclusion. Readable synthetic text appeared in supplied-row diagnostics and known-key checks.

W4: 29 cards, 27 letters including space, readers floor(29x/27), reset each message; emit, cyclic advance, then a permutation touching at most four positions. Structural row 0 is identity. All other rows and all names start blank. The same open 1377 packets supply 766/1027 prefix characters at 75% and 511/1027 at 50%; no fresh case or source was opened.

**Stage 0 PASS.** Both orders, DFS and uncapped best-first, exhaust the same five W4 and two L1249 toy texts as independent brute force (544,320 / 226,800 key candidates). Every toy witness re-encrypts. MRV exactly matches the unchanged 1377 search at 128 nodes, including deepest {control['deepest_emissions']} emissions, domains, failures, propagation counts and frontier. Emit with true rows/blank names recovers EN0 exactly at 50%; wrong prefix is UNSAT. Known-key round trips pass both languages at all nine lengths: 18 messages / 2,054 characters.

**Frozen ordering.** Choose the lowest hidden position, ties by message order, then its letter. Retain this exact emission observation in the state. Explain it backward from the supplied-prefix deck: filter singleton endpoints, then MRV among unresolved move/trajectory cells on its viable path. Resolve that observation before choosing the next letter; fall back to prefix MRV when all emissions are explained. Existing permutation/composition propagators, legal catalogue, physical certifier, 20,000-state / 256 MiB frontier limits, priority formula and abstention margin remain unchanged. Priority uses mean order-5 S + 0.35×decided fraction (empty −3.5); a retained letter observation counts as decided before its move dependencies finish. This is a bounded heuristic with no optimality guarantee.

**Blank runs.** Each 75% call has a 600 s ceiling; 50% uses {1200 if s2['expanded'] else 600} s. Outputs are sealed before grading and independently replayed under legal W4 keys. “—” means no certificate. Partials are not recoveries. BEAM_EXHAUSTED means only the retained, pruned beam emptied; CAPPED means the time limit; neither proves full exhaustion.

{table}

{'Both nulls return nothing and are clean.' if all(z['returned'] is None for z in nulls) else 'Sealed null manual-read verdicts are in VERIFIED receipts.'} Rule 1360 requires unknown-suffix mean order-4 score ≥−2.46; top-two S gap ≤0.00533242768 abstains. {'No 75% plant reaches 98%, so EN1/FI1 at 50% are not run.' if not s1['expanded50'] else 'The75% success triggers all four50% plants.'} The 1334 annealer had 618 EN / 596 FI correct without certificates; no certificate means no numerical accuracy comparison here.

**Scoring visibility.** MRV controls run 60 s each. S-character counts below sum scored character occurrences at enqueue per 1,000 expanded nodes, rather than distinct characters. Emit scores assigned observations; MRV scores physically traced hidden letters. Depths compare different budgets. Emissions count physically explained known prefixes, separately from assigned hidden letters.

{ctable}

**Row ladder at 50%.** Supply the seven most frequent nonzero hidden-suffix letters' true rows (ties by letter ID), identity additionally; all names blank. Try the nested four only for languages where seven certifies; 300 s/call. The nested four rows are EN SPACE/e/t/n and FI SPACE/i/l/s, plus identity. Historical 1377 used thirteen random rows, so selection rules differ.

{ltable}

Finnish returns have one differing character, certified ciphertext-equivalent by two legal keys and exact nine-message replay; supplied-row diagnostics earn no gate credit.

83-card diagnostics: {ixtext} Threefold depth trigger={s3['threefold_deeper']}. No fresh plant, long-job request or actual-input run. Development and supplied-row successes earn no owner-gate credit.

Start 2026-11-17T16:48:34Z; initial disk 65.61 GiB free. Research close {elapsed:.1f}/12,600 awake seconds. Two single-thread workers maximum; timed/reaped children, 3 GiB RSS guard, 6 GiB disk floor; peak {replay['peak_rss_bytes']/1024**2:.1f} MiB. Frozen pins replay. Bulk: generated/em1379; receipts: results/emitbranch_1379_20261117. No private/Eye/fresh input, other-clone write, long job, install, external post or system change.

NEXT: {nexttask}
'''
 (ROOT/'notes/EMITBRANCH_20261117.md').write_text(note)
 summary=f'''<!-- BEGIN_DAILY_EMITBRANCH_1379 -->
## Daily summary — November 17, 2026, step 1379

We tested choosing the next hidden letter before filling the card moves on synthetic English and Finnish practice puzzles.
The small checks and the controls with known moves and keys all passed.
{'The blank searches returned no complete passage with either three quarters or half of each message supplied.' if not good else 'The blank searches recovered at least ninety-eight percent of the text in '+str(len(good))+' of '+str(len(plants))+' practice cases.'}
{'Both shuffled controls returned no text and stayed clean, and finished reports from the other lanes were added to the shared record.' if all(z['returned'] is None for z in nulls) else 'Both shuffled controls received the same physical and readability checks.'}
Readable synthetic passages appeared with a few moves provided, and the next useful test will find which of those provided moves are needed.
<!-- END_DAILY_EMITBRANCH_1379 -->

<!-- BEGIN_EMITBRANCH_1379 -->
## Step 1379 — EMITBRANCH

|Date / Tier 1 / ID|Hypothesis, expected observation and test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1379-CORRECT|Emission-first branching preserves every legal practice text and MRV control.|PASS: W4 five texts / L1249 two texts in both orders and both traversals, independent brute force; MRV 128-node replay with 24 emissions; oracle 1027/1027, wrong prefix UNSAT; 18 round trips / 2054 characters. [Report](EMITBRANCH_20261117.md).|
|2026-11-17 /1379-BLANK|Scoring each hidden-letter choice makes blank W4 search reach certified readable practice texts.|UNCLEAR within caps: certificates {[z['distinct_texts'] for z in calls]}, 98% returns {len(good)}/{len(plants)}, best {best}; depths {[z['deepest_emissions'] for z in calls]}; null clean {nullclean}; no fresh/Eye or owner-gate credit.|
|2026-11-17 /1379-LADDER|Seven and four frequent true rows permit near-plant certificates; 1377 supplied thirteen random rows.|Certificates {[z['distinct_texts'] for z in ladder]}; best {[z['best_correct'] for z in ladder]};300s/call;83-card diagnostic {s3['ix83']}.|

|Date|Step|Solver|Version|Known fraction|Dev result|Budget per call|
|---|---|---|---|---|---|---|
|2026-11-17|1379|indexed exact refill, emission-first, frozen S priority|W4, names unknown, 29 cards|75%=766/1027;50%=511/1027|certificates {[z['distinct_texts'] for z in calls]};98%returns {len(good)}/{len(plants)};nullclean {nullclean}|75%600s;50%{1200 if s2['expanded'] else 600}s;MRV60s;ladder300s|

NEXT: {nexttask}
<!-- END_EMITBRANCH_1379 -->

'''
 ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();assert '<!-- BEGIN_EMITBRANCH_1379 -->' not in old
 folded=[];folded_summaries=[]
 handoffs={
  'step1376_IDEAS_ROWS.md':('notes/BANKREPAIR_20261117.md','Step1376 BANKREPAIR: complete banks0/3; one-letter Finnish repair1027/1027; both nulls clean; no fresh/Eye run.'),
  'step1380_IDEAS_ROWS.md':('notes/PROBEBANK_20261117.md','Step1380 PROBEBANK: mandatory Stage0 stop; deleted true row still admits498261texts, with a readable976/1027 alternative; main/null not run; no gate credit.')
 }
 for path in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  value=path.read_text();old+='\n\n'+value;folded.append(pin(path));folded_summaries.append(handoffs.get(path.name,('notes/IDEAS.md','Folded finished '+path.stem+' into the shared ledger.')));path.unlink()
 ledger.write_text(summary+old)
 readme=ROOT/'README.md';text=readme.read_text();paragraph=f"**Emission-first W4 refill: {len(good)}/{len(plants)} blank-start plant calls return 98%.** [EMITBRANCH](notes/EMITBRANCH_20261117.md) passes all correctness checks; certified counts {[z['distinct_texts'] for z in calls]} at 75%/50%, nulls {'clean' if nullclean else 'not clean'}. No fresh handoff or Eye run.\n\n"
 text=text.replace('# Noita Eye Messages\n\n','# Noita Eye Messages\n\n'+paragraph,1)
 anchor='|---|---|---|---|---|\n';line=f"|2026-11-17 /1379|indexed emission-first; W4, names unknown, 29 cards|75%,766/1027;50%,511/1027|certificates{[z['distinct_texts'] for z in calls]};{len(good)}/{len(plants)} accepted at98%;nullclean={nullclean}|600s;MRV60s;ladder300s|\n"
 if folded_summaries:
  text=text.rsplit('NEXT:',1)[0]+'\n'+'\n'.join('- ['+Path(link).stem+']('+link+'): '+description for link,description in folded_summaries)+'\n\nNEXT: '+nexttask+'\n'
 text=text.replace(anchor,anchor+line,1);text=text.replace('[Receipts](results/index83_1375_20261117/)','[Receipts](results/emitbranch_1379_20261117/)',1);text=text.rsplit('NEXT:',1)[0]+'NEXT: '+nexttask+'\n';readme.write_text(text)
 path=ROOT/'data/research-map.json';data=read(path);node=next(n for n in data['nodes'] if n['id']=='tc-k0-unpowered-1234')
 node['observed']+=f" Step1379 EMITBRANCH: W4,namesunknown,29cards;all correctnesschecks pass;75%/50% certificates{[z['distinct_texts'] for z in calls]};98%returns{len(good)}/{len(plants)};nullclean={nullclean};emissiondepths{[z['deepest_emissions'] for z in calls]};7/4rowladder{[z['distinct_texts'] for z in ladder]};open dev only,no Eye/gate credit."
 for link,description in folded_summaries:
  node['observed']+=' '+description;node['evidence'].append(dict(path=link,label='Finished other-lane report folded during1379'))
 node['next']=nexttask;node['evidence'].append(dict(path='notes/EMITBRANCH_20261117.md',label='Step1379 emission-first exact W4 refill and control comparisons'));data['updated']='2026-11-17';path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 checkpoint('CLOSE',status='COMPLETE',outcome=outcome,accepted98=len(good),plant_calls=len(plants),null_clean=nullclean,handoff=handoff,pending_folded=folded,next=nexttask,report=pin(ROOT/'notes/EMITBRANCH_20261117.md'))
 manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 checkpoint('MANIFEST',regeneration_argv=[['mkdir', '-p', 'generated/em1379/tmp', 'generated/em1379/cache', 'generated/em1379/inputs', 'generated/em1379/outputs', 'results/emitbranch_1379_20261117'], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', 'scripts/em1379_build.py'], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', 'scripts/em1379_run.py', 'init'], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', 'scripts/em1379_run.py', 'stage0'], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', '-c', "import sys;sys.path.insert(0,'scripts');import em1379_run as e;e.timed([e.PY,'-B','scripts/em1379_audit.py'],'independent_brute',180)"], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', 'scripts/em1379_run.py', 'stage1'], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', 'scripts/em1379_run.py', 'stage2'], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', '-c', 'import sys;sys.path.insert(0,\'scripts\');import em1379_run as e;e.timed([e.PY,\'-B\',\'-c\',"import sys;sys.path.insert(0,\'scripts\');from em1379_audit import dependencies;dependencies()"],\'dependency_audit\',30)'], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', 'scripts/em1379_stage3.py', 'stage3'], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', '-c', 'import sys;sys.path.insert(0,\'scripts\');import em1379_run as e;e.timed([e.PY,\'-B\',\'-c\',"import sys;sys.path.insert(0,\'scripts\');from em1379_audit import equivalence;equivalence()"],\'equivalence_diagnostics\',90)'], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', 'scripts/em1379_run.py', 'final_replay'], ['/Users/vycdev/eyeloop/venv/bin/python', '-B', 'scripts/em1379_close.py']],files=manifest,regenerate='python -B scripts/em1379_build.py; python -B scripts/em1379_run.py init; stage0; independent timed em1379_audit.py; stage1; stage2; python -B scripts/em1379_stage3.py stage3; final_replay; python -B scripts/em1379_close.py',dependencies='Python3.12,numpy,Appleclang++; no installs',bulk_bytes=sum(p['bytes'] for p in manifest))
if __name__=='__main__':close()

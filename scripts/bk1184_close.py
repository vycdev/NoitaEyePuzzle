"""Final evidence, shared ledger, map validation, owned-child audit and delivery."""
from bk1184_common import *
def md(x):return json.dumps(x,sort_keys=True)
def main():
 clock('stage5_start');fold()
 # Matched old/new120s comparison is exposed development, not a new gate.
 if not (R/'MATCHED1180_1184.json').exists() and (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>1020:
  from bk1184_benchmark import main as matched_benchmark
  matched_benchmark()
 m=child('scripts/bk1184_audit.py',['sources'],300,'frozen_source_regeneration');assert m['reason']=='EXIT',m
 # Complete still-missing exposed H rows if the original hard budget admits
 # their full600s cap; this does not alter or re-open a frozen recovery gate.
 dev0=read(R/'DEV_LADDER1184.json');late=[]
 from bk1184_stage1 import spec_for,grade
 for row in dev0['rows']:
  if row['rung']!='H' or row['result']['status']!='NOT_RUN_TIME_LIMIT':continue
  if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<690:break
  if not (R/'DEV_LADDER_STAGE1_SEALED1184.json').exists():write(R/'DEV_LADDER_STAGE1_SEALED1184.json',dev0)
  p=next(p for p in read(R/'DEV_INPUT_SEAL1184.json')['packets'] if p['host']==row['host'] and p['case']==row['case']);a=read(ROOT/p['packet']['answer']['path']);r=call(spec_for(a,'H'),600,f'late_H_{row["host"]}_{row["case"]}');r['grade']=grade(r,a);r['initial_stage1_status']=row['result'];r['late_exposed_completion_after_eye']=True;row['result']=r;late.append(dict(host=row['host'],case=row['case'],result=r));write(R/'LATE_EXPOSED_H1184.json',dict(rows=late,no_gate_or_Eye_regrading=True));write(R/'DEV_LADDER1184.json',dev0)
 replaycap=min(180,max(30,int((DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()-55)));m=child('scripts/bk1184_audit.py',['keys'],replaycap,'independent_all_key_replay');assert m['reason']=='EXIT',m
 dev=read(R/'DEV_LADDER1184.json');flex=read(R/'FLEXIBILITY1184.json');gate=read(R/'OWNER_GATE1184.json');eye=read(R/'EYE1184.json');replay0=read(R/'REPLAY1184.json');regen=read(R/'REGENERATION1184.json');controls=read(R/'CONTROLS1184.json');lad=read(R/'LADDER1184.json') if (R/'LADDER1184.json').exists() else {};bench=read(R/'MATCHED1180_1184.json') if (R/'MATCHED1180_1184.json').exists() else None
 now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();remaining=12600-used;readable=bool(list(R.glob('ALERT_*1184.json')));headline='**Readable Eye candidate appeared; exact text, rule and commit are in the ALERT receipt.**' if readable else '**No readable Eye text appeared.**';verdicts={name:dict(status=v['eye']['status'],first_death=v['eye'].get('first_death_cell'),bounds=v['eye_first_death_interval'],rank=v['rank'],label=v['label']) for name,v in eye.items()}
 report=f'''# BINACT — step1184, lane1

{headline} Binary **LP** is compared with **TOPDECK/H27**, the KCLASS two-action host selected by maximum historical mean explored branches at equal120s. That tie-break measures throughput, not distance to a solution. The old K2 label was PLANT_FAIL; PRICE_WALL described K3. Pilot **{dev['verdict']}**, powered hosts **{dev['powered_hosts']}**. Owner gate **{gate['status']}**, selected host/rung **{gate.get('host')}/{gate.get('rung')}**, per-plant correct counts **{gate.get('per_plant_counts')}**. Eye verdicts **{md(verdicts)}**. No broad cipher exclusion or new independent cipher SIGNAL is claimed.

Start **{START.isoformat()}**; deadline **{DEADLINE.isoformat()}**; research/replay checkpoint **{now.isoformat()}**, **{used:.3f}charged awake seconds**. All elapsed time is charged on the nonsleeping Mac. One numerical worker, one library thread,6GiB per solver child. Slow calls replace the owned direct child with the solver and run under foreground libproc memory sampling, timeout and wait4 reaping. Normal allocation, memory kill and time kill controls pass. No ps/top, other-process access, system/power changes or event logs.

## Pins, source and scope

DECODER_FREEZE1180/FREEZE1180 and their code/binaries match. The1106catalogue, encrypter and supervisor are pinned. Public933/959 packet SHA92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f is metadata only until FREEZE1184. Stage0 finished at20:39:03UTC,263.735charged seconds. All generated/temp/cache/book/binary writes remain in ignored generated/bk1184. The shell has no bare python alias; all numerical and housekeeping calls use the supplied venv's absolute Python.

Eight public English books **{[b['book'] for b in read(R/'SOURCES1184.json')['books']]}** were reserved before plants, against only accessible administrative reservation/source metadata. Concurrent1182/1183scientific paths were excluded before content reads; their pending ledger handoffs alone are eligible for verbatim folding. Freshness is conditional on the accessible metadata. The title/language filter admits Middleton volumes and a spelling book: these are public English character-window controls, not independent literary-genre replication or coherent whole passages. Source law is the inherited exact finite4..7character-window grammar with shared plaintext opening/copy/inequality geometry. There is no cipher-output or decoder-outcome selection, key redraw or language score. Dynamic clocks can disrupt ciphertext copies/masks or create doubles; the source is an exposed synthetic prior, not an established Eye-text prior.

Dev plants1184100000–3, paired nulls1184150000–3; fresh ladder1184200000–3/nulls1184250000–3; owner plants1184400000–3/nulls1184450000–3; parent nulls1184300000–3; iid/conditioned seeds1184600000+. Nulls use frozen4-cell block shuffles with detected spans, borders, opening relationships, actual first49mask and body histograms retained. Eye parents have no adjacent doubles, so strict no-double nulls apply. For synthetic parents already containing doubles, the separately declared limit is parent+2. Null construction never consults decoder outcomes.

## Engine and controls

LP uses exactly the1180binary slice: P13,k0,u1,e5, all offsets0, public post49charts, reusable per-letter step1/2. TOPDECK emits from3a, then composes C or tau composed C, tau=(1,4), C=+1mod83; one shared hidden27-bit letter map and injective shared initial glyph naming, reset for each body. No gauge fixes the first action bit.

BINACT branches the action bit of each cell in chronological order within a body. That bit prefix fixes the phase/deck exactly. Each candidate naming coordinate retains the complete set of repeated-letter action requirements from all consumed cells. Incremental bitset domains intersect them, force h when the letter/action is necessary, propagate injective ownership, and check global Hall matching, including repeated occurrences in shared states. MRV selects the body frontier with the fewest supported bits, then supported coordinates. Lookahead **L={controls['lookahead']}** is frozen before plants from reduced-instance measurements of L2/L3, with L1 retained only as a no-future baseline. Memoised dead states include positions, physical states, partial h, naming domains and all candidate requirements; a bare(state,h) cache would be unsound. The exact cache is bounded4096entries, at depths divisible by8 through192. It is disabled for complete key enumeration.

Soundness: a legal completed key chooses an admitted action bit at each frontier; domain intersection, requirement consistency and Hall checks are necessary conditions, and its next Lbits witness lookahead. MRV changes order only. Thus no legal key path is lost before a cap. On complete bit paths, remaining naming coordinates and h are completed; every complete production leaf literally re-encrypts every selected body. A second physical Python replay verifies every returned full/prefix key. Exhaustive enumeration branches all unused key entries as well. No language score, grammatical restriction or scoring-based branch order enters the decoder.

Controls **PASS**:12reduced puzzles,36complete keyset comparisons at L1/L2/L3; two faults independently enumerated UNSAT; h-fixed and no-injectivity mutants caught; supplied-key1027/1027 on both hosts. The initial pass is preserved separately. Before plants, enumeration memoisation was disabled because an enumeration branch that has emitted solutions is not dead; no mismatch had occurred in the initial tiny cases. The genuine future lookahead choice excludes L1. All36comparisons and controls pass again. One duplicate Python keyword caused a syntax error before plant construction; corrected before scientific calls, with no result regrading.

## Exposed development ladder

Each executed call has600s cap. Execution order N,NH24,R,H prioritises the gate-relevant hidden-naming probes; all requested rows are retained. NOT_RUN_TIME_LIMIT means a full600s call could not fit before the70-minute Stage1 boundary. That is the exact finite time blocker, not a missing solver or source implementation. POWERED means at least one NH24/R plant reaches1007/1027 with exact re-encryption; it is not an owner gate.

|Host|Case|Rung|Status|Correct/1027|Seconds|Nodes|max depth|max h fixed|
|---|---|---|---|---|---|---|---|---|
'''
 for v in dev['rows']:
  r=v['result'];report+=f"|{v['host']}|{v['case']}|{v['rung']}|{r['status']}|{r.get('grade',{}).get('correct')}|{r.get('seconds')}|{r.get('nodes')}|{r.get('max_depth')}|{r.get('max_h_fixed')}|\n"
 report+='\nHistorical1180LP at120s: NH24 CAPPED691744768nodes; R CAPPED762245120nodes. Different draws/caps are not a matched speed comparison.\n'
 if bench:
  report+='\nSame new LP development packet, same120s caps, unchanged prior1180binary vs BINACT:\n\n|Rung|Engine|Status|Seconds|Nodes|\n|---|---|---|---|---|\n'
  for v in bench['rows']:r=v['result'];report+=f"|{v['rung']}|{v['engine']}|{r['status']}|{r.get('seconds')}|{r.get('nodes')}|\n"
 else:report+='\nMatched old/new benchmark incomplete: the remaining hard budget did not admit its400s foreground child plus replay/closeout reserve. No matched-cap speed claim is made.\n'
 report+='\n## Flexibility\n\nEvery host receives8iid and8opening-conditioned packets at60s per call. First death is a row-major prefix property: exponential prefix search then exact monotone bisection, with every SAT boundary replayed. Caps preserve certified intervals and never become survival/death points.\n\n'
 for name,v in flex['summaries'].items():report+=f"- **{name}: {v['label']}**, exact iid points{v['exact_iid']}/8, median{v['median']}, certified median interval{v['median_interval']}.\n"
 report+='\nRIGID means iid median<200; FLEXIBLE means at least250; BETWEEN means200–249.5. An undecided censored interval is UNKNOWN_CAPPED, not an invented flexibility label.\n\n## Fresh ladder and owner gate\n\nDECODER_FREEZE1184 precedes all fresh ladder cases. Each executed C24/C12 plant/null call has600s cap, R has900s, without first-plant stopping. Every rung seals both plants and both null outputs before grading. Source, framing, solver, inputs, budget, nulls, readability and success rule are frozen before owner cases.\n\n|Host|Rung|Case|Kind|Status|Correct or readable|\n|---|---|---|---|---|---|\n'
 for v in lad.get('rows',[]):report+=f"|{v['host']}|{v['rung']}|{v['case']}|{v['kind']}|{v['result']['status']}|{v.get('grade',{}).get('correct') if v['kind']=='plant' else v.get('grade',{}).get('readable')}|\n"
 report+=f"\nQualified rungs **{md(lad.get('qualified',{}))}**; gate **{gate['status']}**, **{gate.get('per_plant_counts')}**, marginal **{gate.get('marginal')}**. All8gateoutputs are sealed before answer grading. Any differing selected plaintext is certified by the planted and recovered complete legal keys emitting exactly the same1027glyphs. That explicitly witnesses nontrivial plaintext equivalence; an exactly recovered unique plaintext also passes. Capped plants fail the gate and capped nulls do not certify unreadability. Solver/evaluator files are separated procedurally; there is no claim of an independent evaluator or OS-enforced blinding.\n"
 report+='\n## Eye comparison\n\nFREEZE1184 is pushed before Eye bytes. A crib-only gate creates a written menu draft and authorizes no guessed-crib recovery. The task explicitly requires the separate always-run hidden-h/hidden-naming legality comparison for both hosts. All12controls are identical between hosts:4iid,4opening-conditioned and4strict Eye-parent nulls, frozen seeds. Every initial legality call has at least60s budget; capped/nonexact boundaries are rerun at180s where a full retry fits before the3:05 boundary. A selected Rgate receives its single full900s Eye decode. Any retry omitted for that boundary is explicitly NOT_RUN_TIME_LIMIT. No cap is an UNSAT proof or an exact rank.\n\n'
 for name,v in eye.items():report+=f"- **{name}**: Eye{v['eye']['status']}, firstdeath{v['eye'].get('first_death_cell')}, interval{v['eye_first_death_interval']}, rank{md(v['rank'])}, **{v['label']}**.\n"
 report+='\nSURVIVAL_EXCESS requires a certified20cell gap over every control. NO_EXCESS requires a bound ruling that gap out; otherwise INDETERMINATE. Rank counts with unresolved entries are partial order bounds, not a point rank or p-value. Full-length SAT keys receive independent replay, exact re-encryption and frozen report-only A27v3. Accepted text is preserved with the exact rule and commit in ALERT. No text score influences legality or selection.\n\n## Replay, preservation and delivery\n\n'
 report+=f"Independent replay **{replay0['full_keys']}full keys**, **{replay0['prefix_keys']}prefix keys**, **{replay0['enumerated_keys']}enumerated keys**, **{replay0['emitted_cells']}emitted cells**; **{replay0['expected_mutants_rejected']}intentional invalid mutant outputs rejected**. Every source/solver input and output pin matches. Frozen normalized books and seeds regenerate **{regen['source_replays']}plants** and **{regen['null_replays']}nulls** byte-exactly without a new solver call. Historical and all final frozen source/binary pins match. Peak nonpreflight child RSS **{replay0['peak_nonpreflight_rss_bytes']/1024**2:.3f}MiB**; owned children all reaped; monitor faults **{replay0['monitor_faults']}**. Final supervisor receipt count is recorded in FINAL_QA1184.\n"
 report+='\nLane1 folds all delivered pending handoffs byte-for-byte and checks1182/1183again at closeout, updates the existing research-map node, runs map validation/tests and the staged artifact budget, commits and pushes. Concurrent pushes use pull--rebase and retry. No new AGENTS Completed section, private fixture or scratch search, historical Eye answer, lane2/3scientific output, other-clone write, game/Steam/save/login, contact, external research post, global installation, other-process intervention, settings/power change or event-log access. Only public-book retrieval and authorized Git delivery use the network.\n'
 if remaining>2700:report+=f'\nEarly-close explanation(new1960): {remaining:.1f}seconds remain. All admitted frozen stages and controls are complete; conditional non-admissions and any exact time boundary are recorded above. No unreserved recovery campaign is started merely to consume the remainder.\n'
 nexttask='Derive exact multi-cell action constraints for ciphertext-only binary LP prefixes, with complete reduced keyset controls before another full recovery attempt.'
 report+='\nNEXT: '+nexttask+'\n';(ROOT/'notes/BINACT_20261107.md').write_text(report)
 ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();summary=f'''<!-- BEGIN_DAILY_STEP1184 -->
## Daily summary — November 7, 2026, step 1184

We built one exact puzzle decoder for two rules where each letter chooses between two public deck actions.
It passed complete small-puzzle checks and recovered practice text when enough information was supplied.
The fresh recovery gate finished with status {gate['status']} and character counts {gate.get('per_plant_counts')}.
The real-message comparisons gave {eye['LP']['label']} for the phase rule and {eye['TOPDECK']['label']} for the deck rule, with time-limited cases kept unresolved.
{'A readable Eye candidate is preserved with its exact evidence for independent review.' if readable else 'No readable Eye text appeared, and the next task is to derive stronger constraints across several action choices.'}
<!-- END_DAILY_STEP1184 -->

'''
 if '<!-- BEGIN_DAILY_STEP1184 -->' not in s:s=summary+s
 if '<!-- BINACT1184_ROWS -->' not in s:
  s+='\n\n<!-- BINACT1184_ROWS -->\n\n|Date|Tier|Hypothesis|Test|Verdict|Numbers and evidence|\n|---|---|---|---|---|---|\n'
  s+=f"|2026-11-07|1|Action-bit branching and naming-domain propagation recover binary text-dependent puzzle decks.|12exhaustive puzzles/36keysets;2faults;2mutants; supplied-keycontrols; exposed H/N/NH24/R.|UNCLEAR: {dev['verdict']}; bounded caps remain UNKNOWN.|Powered{dev['powered_hosts']}; gate{gate['status']}{gate.get('per_plant_counts')}. [BINACT](BINACT_20261107.md)|\n"
  for name,v in eye.items():s+=f"|2026-11-07|1|{name} remains legal longer on the Eye messages than matched controls.|8iid/8conditioned flexibility, hidden-h/naming Eye vs12controls,60s then180s capped retries.|UNCLEAR: {v['label']}; no universal family exclusion.|Flex{flex['summaries'][name]['label']}; Eye{v['eye']['status']}, interval{v['eye_first_death_interval']}, rank{md(v['rank'])}. [BINACT](BINACT_20261107.md)|\n"
 assert '<!-- LETTERPHASE1180_ROWS -->' in s,'1180rows absent: restore from preserved step1180note rather than silently omit';ledger.write_text(s)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

{headline}

BINACT uses exact action-bit search for binary LP and TOPDECK/H27. Pilot {dev['verdict']}; fresh gate {gate['status']} at {gate.get('host')}/{gate.get('rung')} with {gate.get('per_plant_counts')}. Flexibility: LP {flex['summaries']['LP']['label']}, TOPDECK {flex['summaries']['TOPDECK']['label']}. Eye legality: LP {eye['LP']['label']}, TOPDECK {eye['TOPDECK']['label']}; capped boundaries remain unresolved. These are finite puzzle-family results.

[Report](notes/BINACT_20261107.md) · [Gate](results/binact_1184_20261107/OWNER_GATE1184.json) · [Prior LETTERPHASE](notes/LETTERPHASE_20261107.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {nexttask}
''')
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes'] if n['id']=='copy-structure-admission-1163');marker=' Step1184 BINACT:'
 node['observed']=node['observed'].split(marker)[0]+marker+f" action-bit engine12exhaustive/36keysets,2faults/2mutants/fullkeycontrolsPASS; exposed{dev['verdict']}{dev['powered_hosts']}; gate{gate['status']}{gate.get('per_plant_counts')}; flexibility{md(flex['summaries'])}; Eye{md(verdicts)}; no readabletext={not readable}.";node['next']=nexttask;node['limits']+=' BINACT caps and censored first-death intervals do not establish broad exclusion or exact survival ranks. Crib gate and ciphertext-only recovery remain separate.'
 if not any(v.get('path')=='notes/BINACT_20261107.md' for v in node['evidence']):node['evidence'].append(dict(label='BINACT two-action engine controls gates and legality',path='notes/BINACT_20261107.md'))
 write(mp,data);mapchecks();clock('stage5_documented');checkpoint('stage5 independent replay full evidence ledger README and research map')
 for _ in range(3):
  fold();mapchecks();checkpoint('stage5 final pending handoff reconciliation')
  pending=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','notes/pending'],text=True).splitlines()
  if not any(v.endswith('_IDEAS_ROWS.md') for v in pending):break
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()];write(R/'GENERATED_MANIFEST1184.json',dict(files=files,source_regeneration='From repository root, with frozen generated inputs/books retained: /Users/vycdev/eyeloop/venv/bin/python -B scripts/m101_1175_limit.py --cap 600 --memory 6442450944 --mode libproc --receipt generated/bk1184/regeneration_monitor.json -- scripts/bk1184_audit.py sources',key_replay='The same supervisor command with scripts/bk1184_audit.py keys replays retained sealed outputs; it makes no new solver call.',historical_campaign=['bk1184_stage0.py','bk1184_controls.py (initial, then revisedv2controls)','bk1184_stage1.py','bk1184_stage2.py','bk1184_stage3.py','bk1184_stage4.py','bk1184_close.py'],do_not_relaunch='Historical stage scripts retain the original hard UTC deadline and frozen seeds; regeneration/replay are separate from a new campaign. Timing/monitor logs cannot be reproduced byte-exactly.',dependencies='Python3.12,numpy,clang++,native macOS libproc;1worker/1librarythread. Public source URLs/normalization hashes in SOURCES1184; all seeds in RESERVATIONS1184 and stage freezes.'))
 children=[json.loads(v) for v in (R/'CHILDREN1184.jsonl').read_text().splitlines()];assert all(v['reaped'] for v in children);write(R/'FINAL_QA1184.json',dict(status='PASS',owned_children=len(children),all_reaped=True,workers=1,library_threads=1,peak_nonpreflight_rss_bytes=max(v['peak_rss_bytes'] for v in children if not v['tag'].startswith('preflight')),clock=clock('stage5_complete'),map_tests='11PASS',artifact_budget='PASS before each checkpoint',owner_gate=gate['status'],readable=readable,pending_requested=read(R/'PINS1184.json')['hosts']));checkpoint('stage5 final ownedchild receipt and compact bulk manifest')
if __name__=='__main__':main()

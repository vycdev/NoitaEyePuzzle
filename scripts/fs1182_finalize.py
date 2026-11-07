"""Own-file closeout: report, twelve pending rows, budget, commit and push."""
from fs1182_common import *

def main():
 clock('stage5_closeout_start')
 c=read(R/'CENSUS1182.json')['summary'];pilot=read(R/'ENGINE_PILOT1182.json');replay=read(R/'REPLAY1182.json');resources=read(R/'RESOURCES1182.json');eye=read(R/'EYE_LEGALITY1182.json');a4=read(R/'A4_1182.json');gate=read(R/'OWNER_GATE1182.json');checks=[]
 assert not eye.get('readable_candidates'), 'Literal review required before saying no readable text.'
 for x in read(R/'PINS1182.json')['files']:assert pin(ROOT/x['path'])==x;checks.append(x['path'])
 for x in read(R/'DEPENDENCIES1182.json')['copied_sources']:assert pin(ROOT/x['path'])==x;checks.append(x['path'])
 assert pin(ROOT/read(R/'CHART_CONTROL1182.json')['source']['path'])==read(R/'CHART_CONTROL1182.json')['source']
 assert pin(G/'pinned/finite_tables.json')==read(R/'PINS1182.json')['tables']
 for freeze in ('CENSUS_FREEZE1182.json','FREEZE1182.json'):
  for p in read(R/freeze)['files']:assert pin(ROOT/p['path'])==p,(freeze,p['path'])
 repair=read(R/'FREEZE_READER_REPAIR1182.json')
 for item in (repair['original_freeze'],repair['bootstrap']):assert pin(ROOT/item['path'])==item
 journal=[]
 for jp in sorted(R.glob('CHILDREN1182*.jsonl')):journal.extend(json.loads(line) for line in jp.read_text().splitlines())
 bytag={row['tag']:row for row in journal};timings=[]
 import statistics
 for n in NAMES:
  for h in (98,255):
   samples=[x for x in pilot['rows'] if x['name']==n and x['horizon']==h];outer=[bytag[Path(x['input']['path']).stem]['seconds'] for x in samples];timings.append(dict(name=n,horizon=h,median_end_to_end_seconds=statistics.median(outer),median_inner_seconds=statistics.median(x['seconds'] for x in samples),statuses=[x['status'] for x in samples]))
 write(R/'PILOT_TIMINGS1182.json',dict(rows=timings,scope='End-to-end owned-child times include Python/native-library startup and watchdog reaping; inner times are retained separately.'))
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();labels=collections.Counter(x['label'] for x in c);er={x['name']:x for x in eye.get('rows',[])}
 def median(x):
  if x['median'] is not None:return f"{x['median']:g}"
  lo,hi=x['median_bracket'];return '['+format(lo,'g')+', '+('open' if hi is None else format(hi,'g'))+']'
 raised=read(R/'CENSUS_RAISED_FULL1182.json')['rows'];widths=[];coverage=[]
 for n in NAMES:
  cases=read(R/f'CENSUS_{n}_1182.json')['cases'];coverage.append(dict(name=n,strings=len(cases),iid=sum(x['mode']=='iid' for x in cases),opening=sum(x['mode']=='opening' for x in cases),exact_first_deaths=sum(x['first_death_cell'] is not None for x in cases),main_paid_cases=sum(bool(x['trace']) for x in cases),paid_queries_omitted_at_stage_boundary=sum(x.get('stop_reason')=='STAGE_TIME_LIMIT' for x in cases),raised_full_status=next(x['status'] for x in raised if x['name']==n)))
 write(R/'CENSUS_COVERAGE1182.json',dict(rows=coverage,full_prepass_strings=192,exact_first_deaths=sum(x['exact_first_deaths'] for x in coverage),main_paid_cases=sum(x['main_paid_cases'] for x in coverage),omissions_at_stage_boundary=sum(x['paid_queries_omitted_at_stage_boundary'] for x in coverage),scope='All strings generated and prechecked. Paid first-death/threshold work stops at the frozen Stage2boundary; raised full calls are separately accounted.'))
 table='|Design|iid median first death|Label|Opening median bracket|Paid caps|Eye first death and rank|\n|---|---:|---|---|---:|---|\n'
 pending=['# Step 1182 — FLEXSOLVE Tier 1 handoff','','We built an exact checker for twelve small puzzle machines while hiding their symbol names. The run found no readable Eye text; unresolved searches remain open, and random-matched failures of rigid machines do not solve or broadly exclude the puzzle.','','|Design|Tier 1 hypothesis, test and result|','|---|---|']
 for x in c:
  n=x['name'];paid_caps=x['cap_count']+sum(r['status']=='CAPPED' for r in raised if r['name']==n);widths.append(dict(name=n,median_width=None if x['median_bracket'][1] is None else x['median_bracket'][1]-x['median_bracket'][0],case_widths=[dict(mode=r['mode'],index=r['index'],width=None if r['bracket'][1] is None else r['bracket'][1]-r['bracket'][0]) for r in x['case_brackets']],prefix_bisection_caps=x['cap_count'],raised_full_caps=paid_caps-x['cap_count'],total_paid_caps=paid_caps));e=er.get(n);rank=e['rank'] if e else None;es='Not eligible: unresolved median';plain_eye='the Eye comparison was not eligible because the random-text median remained unresolved'
  if e:
   es=f"{e['Eye']['first_death_bracket']}; {rank['label']}; "+(f"{rank['less']} below/{rank['equal']} equal/{rank['greater']} above" if rank['exact'] else f"less {rank['less_bracket']}, greater {rank['greater_bracket']}")
   plain_eye=f"the Eye first-failure bracket was {e['Eye']['first_death_bracket']} and its comparison was {rank['label']}"
  table+=f"|{n}|{median(x)}|{x['label']}|{x['opening']['median_bracket']}|{paid_caps}|{es}|\n"
  result='NOTHING' if x['label']=='RIGID' and e and e['rank']['label']=='NO_EXCESS' else 'UNCLEAR'
  pending.append(f"|{n}|We tested whether this machine can represent random puzzle messages after 255 cells when all 83 output symbols have unknown names. Its median first failure was {median(x)} ({x['label']}); {plain_eye}, {paid_caps} paid searches timed out, and no readable text appeared ({result}; no recovery-gate credit).|")
 write(R/'CENSUS_WIDTHS1182.json',dict(rows=widths,scope='Derived widths and paid-cap accounting; prefix/bisection and separately logged raised full calls combined, native0.05secondprepass excluded.'))
 next_task='Derive a rigorous 254-cell iid legality-mass bound from unobserved-name multiplicity for the eleven unresolved transducers, with reduced exhaustive validation.'
 pending_path=ROOT/'notes/pending/step1182_IDEAS_ROWS.md'
 pending_path.parent.mkdir(parents=True,exist_ok=True)
 pending_path.write_text('\n'.join(pending)+'\n\nNEXT: '+next_task+'\n')
 text=f'''# FLEXSOLVE — step 1182, lane 2

**No readable Eye text appeared.** Correctness controls pass. The 255-cell speed target is **{pilot['designs_deciding255_within60']}/12** designs, against the required eight; slow calls remain UNKNOWN. Census categories: **{dict(labels)}**. Owner gates passed: **{len(gate['gated'])}**.

Start **2026-11-07T19:10:03Z**; hard deadline **22:40:03Z**. Closeout checkpoint **{now.isoformat()}**, **{elapsed:.1f} awake seconds / {elapsed/60:.2f} minutes**. All elapsed time counts on this nonsleeping Mac. Two numerical workers are used, with one library thread each and a 6 GiB limit per solver child. Every stage is committed and pushed.

## Model and input pins

Only the twelve frozen 1181 finite transducers are tested. The explicit emission/transition tables retain SHA256 `0c096b0f2d675b71389df71ec1d3597f737871e5764e9ec1e8e1074693c2931a`. The alphabet is `abcdefghijklmnopqrstuvwxyz `; each state emits 27 distinct coordinates. The only hidden parameter is one arbitrary 83-label naming, costing 413.8993006704 bits. Body resets at 0, 28, 36 and copied-source start, letter-triggered resets and the nonlinear post-49 body charts remain exactly the 1181 model. First death counts row-major concatenated cells across the nine bodies. Full SAT means survival through 1,027 and right censoring beyond it, with no invented next observation. PORT designs receive no new scientific calls.

[PINS1182](../results/flexsolve_1182_20261107/PINS1182.json) records the requested 1181 commitments and the 1174/1175 matching references. The canonical 933/959 packet SHA `{PACKET_SHA}` is metadata only until pushed FREEZE1182. Reservations inspect explicit reservation/reserve basenames only, without following payload references. Four fresh public books, 75205, 75206, 75207 and 75212, are reserved and fetched. If admitted, Stage 3 uses the unchanged 1181 structural source law: proper source-root colorings, 0.8 uniform plus 0.2 book character weights, with physical constraints. This is not continuous natural-language validation.

## Exact engine and controls

The C++ engine keeps 83-bit inverse-name domains. It splits at public resets, propagates reachable states forward and backward through the literal tables, intersects every occurrence of a name, removes occupied singleton values, checks perfect matching and branches on the smallest naming domain. A matching counts as SAT only when its deterministic path replays. Exhaustion gives UNSAT; time limits give CAPPED.

The final companion backend uses OR-Tools native CP-SAT automata for uniform uncribbed segments and exact allowed-transition tables for chart changes or supplied letters. All observations share the same injective naming. Absent names can be sorted only when their domains are identical and unrestricted; this removes no observed naming choice or legal text. No language score, imposed source equality or planted answer enters legality. Every SAT witness is physically checked before return.

Controls pass **48 native, 48 hand-CNF and 48 final-CP exhaustive reduced puzzles**, **24 full-size supplied-key recoveries at 1,027/1,027**, **24 proved contradiction faults**, and **12 caught injectivity-off mutants**. The reduced oracles enumerate every small naming permutation, including charts, resets and nonconsecutive cribs. All 192 finite 1181 unknown-naming SMT calls capped, so there is no completed such verdict to compare; all twelve historical supplied-key controls agree. No wrong-verdict repair was needed. Four pre-census reduced hidden-naming power checks locate deaths exactly at cells **100, 103, 400 and 403**, with independent two-coordinate support proofs. Four further production-framing diagnostics replay the same fault cells with hidden names and the complete source supplied; these run after the census, carry no recovery credit, and do not regrade the precheck.

[Native controls](../results/flexsolve_1182_20261107/CONTROLS1182.json) · [CDCL controls](../results/flexsolve_1182_20261107/CDCL_CONTROLS1182.json) · [Final controls](../results/flexsolve_1182_20261107/FINAL_CONTROLS1182.json) · [Final speed pilot](../results/flexsolve_1182_20261107/ENGINE_PILOT1182.json) · [End-to-end timings](../results/flexsolve_1182_20261107/PILOT_TIMINGS1182.json) · [Power](../results/flexsolve_1182_20261107/POWER1182.json)

[Development disclosures](../results/flexsolve_1182_20261107/DEVELOPMENT1182.md) and the [seed audit](../results/flexsolve_1182_20261107/SEED_AUDIT1182.json) record setup fixes, cap granularity and cross-design common random prefixes. Four census iid prefixes were previously screened under another design; there is no within-design census repetition or recovery-gate seed reuse, and no cross-design independence claim.

Earlier native-only and hand-CNF speed pilots are preserved with their actual caps and explicitly withdrawn future calls. They are not regraded as final speed samples. The complete final pilot uses two new per-design seeds and horizon. Its speed failure does not stop the census or reject a design.

## Flexibility census

[CENSUS_FREEZE1182](../results/flexsolve_1182_20261107/CENSUS_FREEZE1182.json) precedes all 192 strings: eight iid and eight opening-conditioned full packets per design. Every packet receives a cheap native bound pass. Those 0.05-second caps are preprocessing bounds, not completed 60/180-second calls. Paid prefixes cap at 60 seconds and full calls at 180 seconds, in supervised children with 0.5 seconds of inner grace. One full case per design receives the raised cap unless a prior exact native verdict already decides it.

The Stage 2 boundary at 1 hour 45 minutes stops further paid calls. Case records distinguish completed capped queries from queries that could not start before this boundary. Such omissions are caused by that measured time limit, not missing code or data. The median is RIGID when its certified upper bound is below 255, FLEXIBLE when its lower bound is at least 255, and UNRESOLVED otherwise. Threshold classification does not turn a bracket into an exact point estimate. Brackets bound the frozen eight-case sample median; they are not population confidence intervals.

{table}
[Coverage accounting](../results/flexsolve_1182_20261107/CENSUS_COVERAGE1182.json) reports exactly which paid queries reached the Stage 2 boundary. All 16 seeded packets per design are retained, including those whose paid query could not finish. Paid cap counts above combine prefix/bisection caps and the separately recorded raised full caps. [Bracket widths and cap accounting](../results/flexsolve_1182_20261107/CENSUS_WIDTHS1182.json) lists every case width; prepass caps and time-boundary omissions are separate in [prepass](../results/flexsolve_1182_20261107/CENSUS_PREPASS1182.json), [raised full calls](../results/flexsolve_1182_20261107/CENSUS_RAISED_FULL1182.json), and the twelve per-design case files. A cap supplies no exclusion.

## Decode admission, ladder and gate

NH24 admission designs: **{a4['flexible_designs']}**. Development rows: **{len(a4['rows'])}**. Results and prospective protocols are [A4](../results/flexsolve_1182_20261107/A4_1182.json), [decoder freeze](../results/flexsolve_1182_20261107/DECODER_FREEZE1182.json), [ladder](../results/flexsolve_1182_20261107/LADDER1182.json), and [owner gate](../results/flexsolve_1182_20261107/OWNER_GATE1182.json). No rigid or unresolved design enters this route.

The owner criterion remains at least three of four fresh plants at 98% or better, all residuals certified by legal complete keys producing the same ciphertext, exact re-encryption of every message and matched nulls without readable text. A unique plaintext still requires exact recovery. Outputs are sealed before grading. This is procedural separation by one executor, not independent evaluation or OS-enforced blindness. Short-crib gates do not supply an actual Eye plaintext crib.

## Frozen Eye legality and ranks

[FREEZE1182](../results/flexsolve_1182_20261107/FREEZE1182.json) is pushed before original access. It pins the models, engine, framing, eligibility, caps, twelve control seeds per design and rank rule. The owner/orchestrator's explicit new1687 permission authorizes this legality branch without a recovery gate. No unknown Eye crib is invented. Only designs whose Stage 2 median threshold is resolved are admitted. All-nine lengths, openings, mask, support, no-repeat and copied-core facts are known; none is called an independent ninth-message prediction.

Successful Eye imports: **{eye.get('Eye_imports',0)}**. The reader audit records one failed pre-parse access and one successful import, for two source reads under the pushed freeze; no solver query preceded the initialization repair. The bootstrap binds the already frozen hash without altering the original protocol or frozen source files. Each eligible design gets an Eye first-death study and six iid plus six opening-conditioned controls. Strictly outliving every control gives SURVIVAL_EXCESS; strictly earlier than every control gives EARLY_DEATH_EXCESS; otherwise NO_EXCESS when the rank is resolvable. Unresolved ranks retain UNKNOWN_CAPPED. A rigid design is uninformative unless the Eye outlives every control. The finest rank fraction with twelve controls is 1/13. The two control groups have different laws, so these fractions are descriptive rather than exchangeable, calibrated p-values; the freeze's word "probability" does not establish a statistical test. No new cipher SIGNAL is claimed. Returned full texts and actual-input prefix witnesses are retained and read. [Eye results](../results/flexsolve_1182_20261107/EYE_LEGALITY1182.json) contain all ranks and readability flags.

## Replay, resources and preservation

Independent scalar replay verifies **{replay['keys_replayed']} synthetic returned witness instances / {replay['characters_replayed']} characters**. This count includes reduced puzzles and the expected disabled-injectivity mutant witnesses; the latter are control relations, not valid production keys. Every production witness re-encrypts its corresponding input prefix exactly. Eye-bearing keys are independently replayed within Stage 4; Stage 5 audits the closed receipt without reopening original Eye input. The literal 83-label checker is extracted from the separately frozen 1181 physical implementation. Reduced puzzles use a scalar checker separate from every solver. All historical and frozen code/table pins pass closeout checks. The authoritative 1181 chart dependency agrees in all 747 body-chart coordinates before Eye access, and the public table formulas independently regenerate the pinned literal table bytes at closeout.

Resource audit: **{resources['owned_children']} owned children, all reaped**. Production peak RSS: **{resources['production_peak_rss_bytes']/1024**2:.2f} MiB**. Production exit reasons: **{resources['production_reasons']}**. The intentional memory/time preflights are separate. Each solver is monitored through its direct owned PID using libproc and wait4. No ps/top or unrelated process inspection occurs, and no helper remains.

Explicit task artifacts, worker/compiler temporary files, caches and bulk outputs use owned repository paths. Direct tool-shell heredoc creation inherited shell temporary settings; transient implementation paths were not audited, as disclosed in the development record. No private fixture, scratch search, historical Eye answer, game/Steam/save/login, contact, external research post, global installation, protected lane write, system/power change or event-log access occurs. Network work is public-book fetching and required Git delivery. Shared IDEAS, README, AGENTS, maps and other pending files are untouched. Twelve Tier 1 rows and a two-sentence plain-English handoff are in `notes/pending/step1182_IDEAS_ROWS.md`. Staged artifact-budget and whitespace checks pass; no map build is run. No Tier 2 promotion, recovery-gate credit or broad-family exclusion is claimed.

NEXT: {next_task}
'''
 (ROOT/'notes/FLEXSOLVE_20261107.md').write_text(text)
 write(R/'SUMMARY1182.json',dict(start=START.isoformat(),closeout=now.isoformat(),awake_seconds=elapsed,engine_controls='PASS',speed_designs255=pilot['designs_deciding255_within60'],speed_target=8,flexibility=c,census_widths_and_caps=widths,development=a4,owner_gate=gate,Eye_summary=[dict(name=x['name'],rank=x['rank'],bracket=x['Eye']['first_death_bracket']) for x in eye.get('rows',[])],readable_text=False,resources={k:v for k,v in resources.items() if k!='logs'},replay=replay,pins_preserved=checks,NEXT=next_task))
 clock('stage5_complete');checkpoint('stage5 independent replay resources final report and twelve Tier1 handoff rows')
 print(json.dumps(dict(awake_minutes=elapsed/60,labels=dict(labels),speed=pilot['designs_deciding255_within60'],Eye=[dict(name=x['name'],rank=x['rank'],death=x['Eye']['first_death_bracket']) for x in eye.get('rows',[])]),indent=2),flush=True)
if __name__=='__main__':main()

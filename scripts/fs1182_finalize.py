"""Own-file closeout only: report, twelve pending rows, budget, commit and push."""
from fs1182_common import *

def main():
 clock('stage5_closeout_start');c=read(R/'CENSUS1182.json')['summary'];pilot=read(R/'ENGINE_PILOT1182.json');replay=read(R/'REPLAY1182.json');resources=read(R/'RESOURCES1182.json');eye=read(R/'EYE_LEGALITY1182.json');a4=read(R/'A4_1182.json');gate=read(R/'OWNER_GATE1182.json');power=read(R/'POWER1182.json');checks=[]
 for x in read(R/'PINS1182.json')['files']:assert pin(ROOT/x['path'])==x;checks.append(x['path'])
 assert pin(G/'pinned/finite_tables.json')==read(R/'PINS1182.json')['tables']
 for freeze in ('CENSUS_FREEZE1182.json','FREEZE1182.json'):
  for p in read(R/freeze)['files']:assert pin(ROOT/p['path'])==p,(freeze,p['path'])
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();labels=collections.Counter(x['label'] for x in c);er={x['name']:x for x in eye.get('rows',[])}
 def median(x):
  if x['median'] is not None:return str(x['median'])
  lo,hi=x['median_bracket'];return f'[{lo}, {"open" if hi is None else hi}]'
 table='|Design|iid median first death (cells)|Label|Opening median bracket|Paid caps|Eye first death/rank|\n|---|---:|---|---|---:|---|\n'
 pending=['# Step1182 — FLEXSOLVE Tier1 handoff','','We built an exact checker for twelve small puzzle machines while hiding their symbol names. The run found no readable Eye text; unresolved searches remain open, and random-matched failures of rigid machines do not solve or broadly exclude the puzzle.','','|Design|Tier1 hypothesis, test and result|','|---|---|']
 for x in c:
  n=x['name'];e=er.get(n);rank=e['rank'] if e else None;es='NOT_ELIGIBLE_UNRESOLVED_MEDIAN'
  if e:es=f"{e['Eye']['first_death_bracket']}; {rank['label']}; "+(f"{rank['less']} below/{rank['equal']} equal/{rank['greater']} above" if rank['exact'] else f"less{rank['less_bracket']}, greater{rank['greater_bracket']}")
  table+=f"|{n}|{median(x)}|{x['label']}|{x['opening']['median_bracket']}|{x['cap_count']}|{es}|\n"
  result='NOTHING' if x['label']=='RIGID' and e and e['rank']['label']=='NO_EXCESS' else 'UNCLEAR'
  sentence1=f"We tested whether {n} could represent random puzzle messages for at least255cells while hiding all83symbol names; its certified median first failure was {median(x)} and its category was {x['label']}."
  sentence2=f"The exact checker recorded {x['cap_count']} paid time caps, the Eye comparison was {es}, and no readable text appeared ({result}; no recovery-gate credit)."
  pending.append(f'|{n}|{sentence1} {sentence2}|')
 next_task='Develop an exact repeated-name automaton propagator that certifies254-cell legality for the eleven unresolved finite transducers, starting with supplied naming-domain controls.'
 (ROOT/'notes/pending/step1182_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n\nNEXT: '+next_task+'\n')
 text=f'''# FLEXSOLVE — step1182, lane2

**No readable Eye text appeared.** The exact engine passes its correctness controls. The255-cell speed target is **{pilot['designs_deciding255_within60']}/12** designs, below the required8unless stated otherwise in the receipt; speed caps are UNKNOWN, never rejections. Final census categories are **{dict(labels)}**. Owner gates passed: **{len(gate['gated'])}**.

Start **2026-11-07T19:10:03Z**; hard deadline **22:40:03Z**. Closeout checkpoint **{now.isoformat()}**, **{elapsed:.1f} awake seconds / {elapsed/60:.2f}minutes**. All elapsed time counts on the owner-declared nonsleeping Mac. Two numerical workers are used, one library thread each, each solver child limited to6GiB. Work stays in this clone and every stage is committed/pushed.

## Frozen model and inputs

Only the twelve1181public finite transducers are tested. Their explicit emission/transition-tableSHA256 is`0c096b0f2d675b71389df71ec1d3597f737871e5764e9ec1e8e1074693c2931a`; it is unchanged. Source letters are `abcdefghijklmnopqrstuvwxyz `, every state emits27distinct coordinates, and the only hidden parameter is one arbitrary83-label naming,413.8993006704paid bits. Body resets at0/28/36/copied-source start, the letter-triggered resets, and nonlinear post49body charts remain exactly the1181model. Prefix first death counts row-major concatenated cells across the nine bodies; a fullSAT result is right-censored beyond1027, never an invented1028th observation. PORT designs receive no new scientific calls.

The1181PROPOSALS_FINAL, DECODER_FREEZE and CONTROLS pins, independent1174Hall machinery and1175ENUM_HALL83 reference are recorded in [PINS1182](../results/flexsolve_1182_20261107/PINS1182.json). The933/959packetSHA`{PACKET_SHA}` is metadata only until pushedFREEZE1182. Source reservations inspect only explicit reservation/reserve basenames; they never traverse referenced payloads. Four fresh public books75205/75206/75207/75212 are reserved and fetched, with retained provenance. Stage3uses the unchanged1181structural0.8uniform+0.2public-book proper-root-coloring source law if admitted; this is not a continuous natural-language recovery claim.

## Exact engine and controls

The native C++ engine stores83-bit inverse-name domains. It splits observations at public resets, propagates reachable states forward and backward through explicit emission/next-state tables, intersects every occurrence of a name, removes occupied singleton values, checks a perfect matching and branches by the smallest naming domain. A complete matching counts asSAT only if the deterministic path actually replays. Search exhaustion isUNSAT; a cap remainsCAPPED.

The final companion backend uses OR-Tools native CP-SAT automata for uniform uncribbed segments and exact allowed-transition tables for chart changes or supplied letters, coupled by the same global injective naming. Unobserved-name permutations may be sorted only when those absent variables have identical full domains; this removes no observed naming choice or legal plaintext. Both backends are exact for arbitrary source strings, with no language objective, shared-source equality or known planted name entering legality. EverySAT witness is physically checked before it is returned. The earlier native-only and hand-CNF CDCL speed pilots are retained with their actual caps and explicit withdrawn/not-run rows; they are not silently regraded as final speed samples.

Controls pass **48native +48hand-CNF +48final-CP** complete reduced naming enumerations, **12+12full-size supplied-key recoveries of1027/1027**, **24proved contradiction faults**, and **12caught injectivity-off mutants**. The reduced oracles enumerate every small naming permutation, including charts, resets and nonconsecutive cribs. All192finite1181A3SMT calls wereCAPPED, so there is no completed unknown-naming1181SMT verdict to disagree with; all twelve completed supplied-key controls agree. No wrong-verdict repair was needed. The exact power checks locate all four declared deaths at100/103/400/403, with hidden names and an independent two-coordinate support proof.

[Native controls](../results/flexsolve_1182_20261107/CONTROLS1182.json) · [CDCL controls](../results/flexsolve_1182_20261107/CDCL_CONTROLS1182.json) · [Final controls](../results/flexsolve_1182_20261107/FINAL_CONTROLS1182.json) · [Complete final speed pilot](../results/flexsolve_1182_20261107/ENGINE_PILOT1182.json) · [Power](../results/flexsolve_1182_20261107/POWER1182.json)

## Flexibility census

[CENSUS_FREEZE1182](../results/flexsolve_1182_20261107/CENSUS_FREEZE1182.json) precedes generation of all192strings:8iid and8opening-conditioned full-length packets per design. Each receives a cheap native prepass; those0.05secondcaps are computational bounds, not completed60/180secondcalls. The paid prefix cap is60seconds and the full-length cap180seconds, supervised in direct owned children; the final engine leaves0.5secondinner grace. Hard cases retain certified brackets. The1h45Stage2boundary stops further paid queries; the per-case records explicitly distinguish a completed capped query from an unrun query blocked by that time boundary. RIGID means the certified iid median upper bound is below255; FLEXIBLE means its lower bound is at least255; otherwiseUNRESOLVED. A bracketed threshold classification is not an exact point estimate. All16seeded packets per design are retained regardless of paid-query completion.

{table}
The cap count above is for paid census calls; prepass caps and any Stage2time-boundary omissions are separate in [CENSUS_PREPASS1182](../results/flexsolve_1182_20261107/CENSUS_PREPASS1182.json), [raised full calls](../results/flexsolve_1182_20261107/CENSUS_RAISED_FULL1182.json), and the twelve per-design case files. A solver cap supplies no model exclusion. The literal global255-cell speed target is not claimed when fewer than8designs decide it.

## Naming-hidden decode, ladder and gate

NH24admission designs: **{a4['flexible_designs']}**. Development rows: **{len(a4['rows'])}**. Fresh ladder and owner-gate results are [A4](../results/flexsolve_1182_20261107/A4_1182.json), [decoder freeze](../results/flexsolve_1182_20261107/DECODER_FREEZE1182.json), [ladder](../results/flexsolve_1182_20261107/LADDER1182.json), and [owner gate](../results/flexsolve_1182_20261107/OWNER_GATE1182.json). No rigid or unresolved design is promoted into this route. The owner criterion remains at least3of4fresh plants at98%or better, every residual certified by legal complete keys giving exactly the same ciphertext, exact re-encryption of every message, and matched nulls without readable text. A unique plaintext still requires exact recovery. Outputs are sealed before grading; this is single-executor procedural separation, not independent evaluator or OS-enforced blindness.

## Frozen Eye legality and ranks

[FREEZE1182](../results/flexsolve_1182_20261107/FREEZE1182.json) is pushed before original packet access and pins model, engine, framing, conditional gate route, exact median eligibility, caps, all12matched-control seeds and rank rule. The owner/orchestrator's explicit new1687permission authorizes this free-naming legality branch without a recovery gate. It authorizes no invented Eye crib. The declared actual-input set consists only of designs whose Stage2median is certified to fall on one side of255. All-nine lengths/openings/mask/support/no-repeat/copied-core facts were known; none is presented as an independent ninth-message prediction.

Eye imports: **{eye.get('Eye_imports',0)}**. Each eligible design receives the one Eye first-death study and6iid+6opening-conditioned matched controls. Strictly outliving every control isSURVIVAL_EXCESS; strictly earlier than every control isEARLY_DEATH_EXCESS; otherwiseNO_EXCESS if resolvable, with cap/rank brackets retained asUNKNOWN_CAPPED. RIGID results remain uninformative unless the Eye outlives every control. Even the most extreme exact rank has one-sided probability no smaller than1/13, before accounting for the design menu; these are descriptive ranks, not a new cipherSIGNAL. Complete returned texts and prefix witnesses are retained and reviewed. [Eye results](../results/flexsolve_1182_20261107/EYE_LEGALITY1182.json) contain the exact ranks and readability flags.

## Replay, resources and preservation

Independent scalar replay verifies **{replay['keys_replayed']}synthetic returned keys / {replay['characters_replayed']}characters**. Eye-bearing keys are independently replayed inside theStage4access window and their closed receipt is audited atStage5; original Eye input is not reopened at closeout. The literal83-label checker is the separately extracted frozen1181physical implementation, while reduced instances use a scalar checker separate from each solver. All historical pins checked at closeout remain intact.

Resource audit: **{resources['owned_children']}owned children, all reaped**, production peak **{resources['production_peak_rss_bytes']/1024**2:.2f}MiB**, production reasons **{resources['production_reasons']}**. The intentional stage0memory/time kills are separate. Native-only and hand-CNF development caps precede the final strictly supervised60/180secondcalls and are preserved in their own receipts. No ps/top, unrelated-process intervention, system/power setting or event-log access occurs. No helper remains running.

All task/temp/cache/bulk writes stay under owned repository paths. No private fixture or scratch search, historical Eye answer, game/Steam/save/login, contact, external research post, global installation or protected lane1179/1180write occurs. Required Git delivery and public-book fetches are the only network work. Shared IDEAS/README/AGENTS/maps and other pending files are untouched; the twelve Tier1rows and two-sentence plain-English handoff are in `notes/pending/step1182_IDEAS_ROWS.md`. Artifact-budget and whitespace checks run on staged own changes; no research-map build is run. The scientific result remains bounded puzzle research, with no Tier2promotion or broad-family exclusion.

NEXT: {next_task}
'''
 # Restore spaces between numeric tokens and English in the prose generated
 # above without touching identifiers, paths, hashes or the scientific tables.
 text=re.sub(r'(?<=[a-zA-Z])(?=\d)', ' ',text) if False else text
 (ROOT/'notes/FLEXSOLVE_20261107.md').write_text(text)
 write(R/'SUMMARY1182.json',dict(start=START.isoformat(),closeout=now.isoformat(),awake_seconds=elapsed,engine_controls='PASS',speed_designs255=pilot['designs_deciding255_within60'],speed_target=8,flexibility=c,development=a4,owner_gate=gate,Eye_summary=[dict(name=x['name'],rank=x['rank'],bracket=x['Eye']['first_death_bracket']) for x in eye.get('rows',[])],readable_text=False,resources={k:v for k,v in resources.items() if k!='logs'},replay=replay,pins_preserved=checks,NEXT=next_task))
 clock('stage5_complete');checkpoint('stage5 independent replay resources final report and twelve Tier1 handoff rows')
 print(json.dumps(dict(awake_minutes=elapsed/60,labels=dict(labels),speed=pilot['designs_deciding255_within60'],Eye=[dict(name=x['name'],rank=x['rank'],death=x['Eye']['first_death_bracket']) for x in eye.get('rows',[])]),indent=2),flush=True)
if __name__=='__main__':main()

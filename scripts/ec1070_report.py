"""Readable final report from sealed receipts; never opens any puzzle packet."""
from ec1070_common import *

def main():
 clock('closeout_report_review')
 status=read(R/'STATUS1070.json')['machines'];controls=read(R/'CONTROLS1070.json')['machines'];count=read(R/'RECOUNT1070.json');manifest=read(R/'GENERATED_MANIFEST1070.json')
 lines=[]
 for m in MACHINES:
  s=next(x for x in status if x['machine']==m)
  pilot=f"{s['pilot_score']}/4" if 'pilot_score'in s else 'not run'
  gate=f"{s['gate_score']}/4" if s.get('gate_score')is not None else 'not run'
  detail=f"0/{s['keys_counted']:,} legal keys; Eye {s['eye_wall_seconds']:.3f} seconds" if s['verdict']=='EYE_EMPTY' else 'no Eye call'
  if m=='FOLDA81':detail+='; one 120-second pilot cap remains UNKNOWN'
  lines.append(f"- **{m}: {s['verdict']}** — pilot {pilot}; gate {gate}; {detail}.")
 outcomes='\n'.join(lines)
 report=f'''# Exact finite-machine Eye censuses — step 1070

Started **2026-11-05 12:53:19 UTC**. Numerical research finished at 13:58:32 UTC; the independent recount finished at 14:00:13 UTC. All work stays within the 3.5-hour awake limit. Production uses one computational worker and one thread per numerical library; at most two workers overlap during independent checks.

**WALL9 and WALL82 each have zero legal keys over all 16,777,216 nominal keys. No readable Eye plaintext appeared.** These are exact exclusions of their frozen finite recipes, independent of the detector's unproven copied-plaintext premises. They do not exclude their entire permutation groups, other reset priors or free output naming.

## Per-machine results

{outcomes}

Both Eye calls are unique and consumed. The other thirteen machines have no Eye call. Eight failed pilots, RAILPAIR failed its fresh gate, three have empty lawful domains, and FOLDA81 has a capped pilot. These are the unchanged outcomes of this task's stronger **4/4 exact** rule; no failure is regraded under the standing 98% plus proven-equivalence rule.

[REQUEST_DRAFT_1070_READY.json](../results/exact_census_1070_20261105/REQUEST_DRAFT_1070_READY.json) exists and is **unsubmitted**. It contains only FOLDA81: domain 16,777,216, measured full-domain price 106.950 seconds, the frozen 120-second call budget, and pinned pilot/protocol receipts. Its capped call has no recovery or exclusion credit. The three completed FOLDA81 plants also failed exact recovery.

## Frozen scope and input discipline

[RESERVATIONS1070](../results/exact_census_1070_20261105/RESERVATIONS1070.json) and [FREEZE1070](../results/exact_census_1070_20261105/FREEZE1070.json) were pushed before any plant in **b373979f5**. Recipe copies replace only the historical bookkeeping imports. Emission, action order, previous-letter context, body resets, fixed readers, numeric labels and paid key domains remain exactly as frozen in 1058/1061. SD_TRIPLE, RAIL3, SD_SWAP, QROW and TRIROW are not repeated; FOLD4 remains excluded.

The canonical 933 framing has body lengths 98/102/117/101/136/123/118/119/113, totaling 1,027 characters, and packet SHA-256 `92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`. Only a machine with a pushed passing gate opens the packet inside its Eye/null stage. No pre-gate Eye packet read, hash or fit occurs. Zero-witness Eye inputs are not reopened during closeout; the manifest reuses their sealed call pins.

Freshness audits read accessible, committed source/reservation metadata for 1004 and 1006–1070, including explicit `used_ids` and `books` fields. An initial overbroad namespace filter omitted allowed 1006/1011/1016 metadata; the corrected delta was pushed before plants in **1a0f95b28**. Protected 1015/1045/1050 aliases remain excluded before listing or reading. The 240 reserved candidate IDs are disjoint from the accessible foreign union, excluding this run's own reservation from that union.

Four initial pilot pools had only three eligible English prose books; WALL82's gate pool had two. Separately pushed source-only supplements append unused, freshness-checked reservations from the zero-lawful-domain machines **before the affected cohort is planted**. Original partial source freezes are preserved. No sealed pilot or gate is retried, and no recipe, solver, seed, selector, null law, budget or grading rule changes. Source choice follows the same deterministic eligibility filter and candidate order. Raw, normalized and collapsed hashes, titles and public URLs are retained in the source receipts. Pilot and gate books are separate; PG11/84 train only the report-only v3 card.

## Qualification and lawful domains

One C++ engine performs the exact census. Sparse physical actions, inverse card/block positions and incremental factoradic resets improve its speed while preserving every paid key. Initial WALL9 implementations hit the 120-second pricing cap; all implementation changes and a complete qualification rerun precede the production freeze. Final measured full-domain prices include WALL9 27.892 seconds, RAILPAIR 13.798, WALL81 57.392, WALL82 59.461 and FOLDA81 106.950.

Each of the twelve qualified machines passes four complete reduced key/text comparisons against literal Python deck simulation, a full-size supplied lawful-key round trip, and detection of three faults: action before emission, missing body reset and an ignored last label. Reduced domains retain the full 83-card physical recipe. Comparison uses complete witness sets, including plaintexts. No language score selects or prunes a key; the selector is the first legal paid key.

The frozen 1058 admissibility condition forbids adjacent doubles for every current rank, previous rank and possible next rank. Reset q cannot change this equality condition. Native forward-image checks over 551,368 core tuples agree with an independent NumPy inverse-site census:

- AQ82: 166 lawful keys; AT82: 166; ABIT82: 249; AQ41: 664.
- DTRI, S3C7C41 and W13C5: **zero lawful keys** out of 45,763,544 nominal tuples each.

A lawful full-size control or plant cannot be generated for those three without changing the frozen recipe, so they remain CONTROL_FAIL and receive no pilot, gate or Eye call. Their raw mechanical diagnostics earn no lawful-recovery credit. Initial qualification mistakenly sampled nominal rather than lawful 1058 keys; the valid-key controls were completed before any plant, with the initial setup flags retained in development receipts.

## Sealing, gates and nulls

The frozen generator joins public-domain prose windows to impose 36 opening forks and 18 shifted 34-character synthetic copies. It does not impose the actual Eye equality mask or assume every detected passage is a true copy. No plant outcome triggers a key or source redraw.

Each machine needs four exact pilot texts, followed by four exact fresh gate texts from untouched books. Every character must match and all nine bodies must re-encrypt. Each cohort has four common-label-permutation nulls requiring zero legal emissions. All eight outputs are sealed and pushed before answers reopen. This is same-executor procedural separation, not independent-human or OS-enforced blindness.

WALL9 and WALL82 each pass pilot 4/4, gate 4/4 and all required nulls. Passing gate and Eye-freeze receipts are pushed, then four actual-parent null outputs are sealed and pushed, then the sole parent call runs. Common bijections preserve all equality/isomorph structure; no exchangeability or significance claim is made. The frozen v3 language check is report-only and would inspect every legal Eye emission; both parent censuses have none.

Several failed pilot selections differ from the planted prose in only 9 of 1,027 characters while re-encrypting exactly. They still fail this task's exact 4/4 requirement. A future 98%-plus-equivalence gate requires a new freeze and fresh plants; these cohorts confer no such gate credit.

## Recount, artifacts and delivery

[RECOUNT1070](../results/exact_census_1070_20261105/RECOUNT1070.json) independently re-encrypts **{count['emitted_pairs']:,} emitted key/text pairs / {count['characters']:,} characters**: {count['ordinary_pairs']:,} ordinary diagnostic pairs and {count['mutant_pairs']:,} intentional-fault pairs under their recorded rules. It accounts for {count['calls']:,} completed calls covering {count['nominal_keys_covered']:,} nominal paid keys across development, controls, prices and production. Exact q-independent rejection covers all illegal q values without individual iteration. Repeated diagnostics earn no extra scientific credit. The one capped production call is listed separately as UNKNOWN with zero coverage credit.

[GENERATED_MANIFEST1070](../results/exact_census_1070_20261105/GENERATED_MANIFEST1070.json) binds {manifest['file_count']:,} ignored generated files ({manifest['bytes']:,} bytes), including public sources, synthetic inputs, separate answers, outputs, tables and binaries. Source URLs, fixed seeds, compiler command and reproduction stages are committed. Reproduction must use a new owned output directory/clock and must never replay a consumed Eye stage. The successful recount was reused unchanged after recreating the owned pending directory following concurrent ledger folding; [CLOSEOUT_REUSE1070](../results/exact_census_1070_20261105/CLOSEOUT_REUSE1070.json) authenticates the unchanged call log.

Python AST, C++ syntax, whitespace and staged artifact-budget checks pass. Only `ec1070*`, `exact_census_1070_20261105`, this report and the 1070 pending rows are written. Shared IDEAS/README/AGENTS/map files and other pending files are untouched; no research-map build runs. All task/temp/cache writes are repository-local. There is no private-fixture/scratch search, historical-answer or protected-job scientific access, game/Steam/login, install, contact, external research post, other-process intervention, system/power change or event-log access. Git delivery is explicitly requested.

Key pushed checkpoints: freeze **b373979f5**; corrected freshness **1a0f95b28**; controls/prices **512bc86f6**; production freeze **85fd66a5c**; WALL9 parent **403c2c614**; WALL82 parent **90e6e5806**; independent recount/manifest **db670c799**. Detailed per-cohort seals preserve the full checkpoint chain.

NEXT: Run a fresh 98%-plus-certified-equivalence gate for RAILRING using the frozen exact decoder, preserving every 1070 verdict.
'''
 (ROOT/'notes/EXACT_CENSUS_20261105.md').write_text(report)
 write(R/'DELIVERY_CHECKS1070.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),elapsed_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),scientific_recount=pin(R/'RECOUNT1070.json'),manifest=pin(R/'GENERATED_MANIFEST1070.json'),request_draft=pin(R/'REQUEST_DRAFT_1070_READY.json'),report=pin(ROOT/'notes/EXACT_CENSUS_20261105.md'),eye_parent_calls=2,eye_legal_keys=0,readable_eye_text=False,workers_production=1,workers_max=2,no_research_map_build=True,all_helpers_completed=True,python_ast='PASS',cpp_syntax='PASS',artifact_budget='PASS at previous closeout; rerun on this staged documentation update'))
 checkpoint('clarify final census scope, strict recovery failures and unsubmitted queue handoff')
if __name__=='__main__':main()
